#!/usr/bin/env python3
"""Single resolver for paths, tools, fonts and secrets used by every director script.

  python3 config.py show [--json]        print what this machine resolves to (never prints secret values)
  python3 config.py font "Montserrat Black"   find a font file, list the searched folders if not found

Resolution order (first hit wins):
  library     $DIRECTOR_LIBRARY  ->  profile "library"  ->  <skill>/library  ->  none
  home        $DIRECTOR_HOME  ->  $XDG_CONFIG_HOME/director  ->  %APPDATA%/director (Windows)  ->  ~/.config/director
  tool X      profile "tools".X  ->  $DIRECTOR_<X> (e.g. DIRECTOR_FFMPEG)  ->  PATH  ->  known per-OS install folders
  fonts       profile libraries.fonts_dir(s)  ->  $DIRECTOR_FONTS (os.pathsep list)  ->  per-OS font folders  ->  <skill>/assets/fonts
  secrets     process environment  ->  <home>/.env  (parsed as KEY=VALUE data, never executed)

Import from other scripts:  from config import cfg, die, out_path, ffmpeg_cmd
"""
import argparse, json, os, platform, re, shutil, stat, sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SYSTEM = platform.system()          # 'Darwin' | 'Linux' | 'Windows'


# --------------------------------------------------------------------------- errors
class DirectorError(Exception):
    """Expected, user-facing error: printed as one line, exit code 2."""


def die(msg, code=2):
    sys.stderr.write("error: " + str(msg).strip().replace("\n", " ") + "\n")
    sys.exit(code)


def main_guard(fn):
    """Run fn(); turn DirectorError/KeyboardInterrupt/OSError into a one-line error and non-zero exit."""
    try:
        return fn()
    except DirectorError as e:
        die(e)
    except KeyboardInterrupt:
        die("interrupted", 130)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        die(f"{type(e).__name__}: {e}")
    except Exception as e:  # noqa: BLE001 - subprocess.CalledProcessError and friends: one line, no traceback
        import subprocess
        if isinstance(e, subprocess.CalledProcessError):
            tail = (e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or "")).strip().splitlines()
            die(f"{Path(str(e.cmd[0])).name} failed (exit {e.returncode}): {tail[-1][:200] if tail else ''}")
        if os.environ.get("DIRECTOR_DEBUG"):
            raise
        die(f"unexpected {type(e).__name__}: {e} (set DIRECTOR_DEBUG=1 for the traceback)", 1)


# --------------------------------------------------------------------------- home / profile
def director_home():
    if os.environ.get("DIRECTOR_HOME"):
        return Path(os.environ["DIRECTOR_HOME"]).expanduser()
    if os.environ.get("XDG_CONFIG_HOME"):
        return Path(os.environ["XDG_CONFIG_HOME"]).expanduser() / "director"
    if SYSTEM == "Windows" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "director"
    return Path.home() / ".config" / "director"


def profile_path():
    return director_home() / "profile.json"


def env_path():
    return director_home() / ".env"


def load_profile():
    p = profile_path()
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise DirectorError(f"profile {p} is not valid JSON (line {e.lineno}): fix or re-run onboarding")


# --------------------------------------------------------------------------- dotenv (data only)
_ENV_LINE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$")


def parse_env(path):
    """Parse KEY=VALUE lines. Never sources or evaluates anything: no $VAR expansion, no command substitution."""
    out = {}
    p = Path(path)
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = _ENV_LINE.match(line)
        if not m:
            continue
        k, v = m.group(1), m.group(2)
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        else:
            v = v.split(" #", 1)[0].strip()
        out[k] = v
    return out


def env_file_mode_ok(path=None):
    """True if the .env file is not readable by group/others (POSIX). None if not applicable."""
    p = Path(path or env_path())
    if not p.exists() or os.name != "posix":
        return None
    return (p.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO)) == 0


def secret(name, required=True):
    """Return a secret from the environment or the .env file. Never logs or prints it."""
    v = os.environ.get(name)
    if v:
        return v
    v = parse_env(env_path()).get(name)
    if v:
        return v
    if required:
        raise DirectorError(f"{name} not set: export it or put it in {env_path()} (chmod 600)")
    return None


def secret_source(name):
    if os.environ.get(name):
        return "env"
    if parse_env(env_path()).get(name):
        return ".env" if env_file_mode_ok() is not False else ".env (WARNING: readable by others, run chmod 600)"
    return None


# --------------------------------------------------------------------------- library
def library_dir(profile=None):
    cands = []
    if os.environ.get("DIRECTOR_LIBRARY"):
        cands.append(("env DIRECTOR_LIBRARY", os.environ["DIRECTOR_LIBRARY"]))
    prof = profile if profile is not None else (load_profile() or {})
    lp = prof.get("library") or (prof.get("libraries") or {}).get("library_dir")
    if lp:
        cands.append(("profile", lp))
    cands.append(("skill default", str(SKILL_DIR / "library")))
    for src, c in cands:
        p = Path(c).expanduser()
        if p.is_dir():
            return p, src
    return None, None


# --------------------------------------------------------------------------- tools
_TOOL_EXTRA = {
    "Darwin": {"blender": ["/Applications/Blender.app/Contents/MacOS/Blender"],
               "ffmpeg": ["/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"],
               "ffprobe": ["/opt/homebrew/bin/ffprobe", "/usr/local/bin/ffprobe"]},
    "Linux": {"blender": ["/snap/bin/blender", "/usr/bin/blender"]},
    "Windows": {"blender": [r"C:\Program Files\Blender Foundation\Blender\blender.exe"],
                "ffmpeg": [r"C:\ffmpeg\bin\ffmpeg.exe"], "ffprobe": [r"C:\ffmpeg\bin\ffprobe.exe"]},
}


def tool(name, profile=None):
    """Absolute path of an executable or None."""
    prof = profile if profile is not None else (load_profile() or {})
    for c in [(prof.get("tools") or {}).get(name), os.environ.get("DIRECTOR_" + name.upper().replace("-", "_"))]:
        if c and Path(c).expanduser().exists():
            return str(Path(c).expanduser())
    w = shutil.which(name)
    if w:
        return w
    for c in _TOOL_EXTRA.get(SYSTEM, {}).get(name, []):
        if Path(c).exists():
            return c
    return None


def need_tool(name):
    p = tool(name)
    if not p:
        raise DirectorError(f"{name} not found (PATH, $DIRECTOR_{name.upper()} or profile 'tools'); run doctor.py")
    return p


def ffmpeg_cmd(*args):
    """ffmpeg with -nostdin (never eats a caller's stdin) and quiet logging."""
    return [need_tool("ffmpeg"), "-nostdin", "-hide_banner", "-v", "error", *args]


def ffprobe_json(path):
    import subprocess
    if not Path(path).is_file():
        raise DirectorError(f"input not found: {path}")
    r = subprocess.run([need_tool("ffprobe"), "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise DirectorError(f"ffprobe cannot read {path}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)


def video_size(path):
    """Displayed (rotation-corrected) width, height and duration of a video."""
    j = ffprobe_json(path)
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), None)
    if not v:
        raise DirectorError(f"no video stream in {path}")
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    rot = int((v.get("tags") or {}).get("rotate", rot))
    if abs(rot) % 180 == 90:
        w, h = h, w
    dur = float(j.get("format", {}).get("duration") or v.get("duration") or 0)
    return w, h, dur


# --------------------------------------------------------------------------- fonts
def font_dirs(profile=None):
    prof = profile if profile is not None else (load_profile() or {})
    libs = prof.get("libraries") or {}
    dirs = []
    for k in ("fonts_dir", "fonts_dirs"):
        v = libs.get(k)
        dirs += [v] if isinstance(v, str) else list(v or [])
    if os.environ.get("DIRECTOR_FONTS"):
        dirs += os.environ["DIRECTOR_FONTS"].split(os.pathsep)
    home = Path.home()
    if SYSTEM == "Darwin":
        dirs += [home / "Library/Fonts", "/Library/Fonts", "/System/Library/Fonts", "/System/Library/Fonts/Supplemental"]
    elif SYSTEM == "Windows":
        dirs += [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
                 Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local")) / "Microsoft/Windows/Fonts"]
    else:
        dirs += [home / ".local/share/fonts", home / ".fonts", "/usr/local/share/fonts", "/usr/share/fonts"]
    dirs.append(SKILL_DIR / "assets" / "fonts")
    seen, out = set(), []
    for d in dirs:
        p = Path(d).expanduser()
        if str(p) not in seen:
            seen.add(str(p)); out.append(p)
    return out


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def find_font(names, profile=None):
    """names: list of family/file stems ('Montserrat Black', 'Montserrat-Black.ttf') or absolute paths.
    Returns (path or None, searched_dirs). Exact stem match beats substring match."""
    if isinstance(names, str):
        names = [names]
    dirs = font_dirs(profile)
    for n in names:
        if n and os.path.isabs(os.path.expanduser(n)) and Path(n).expanduser().is_file():
            return str(Path(n).expanduser()), dirs
    files = []
    for d in dirs:
        if d.is_dir():
            for root, _, fs in os.walk(d):
                files += [Path(root) / f for f in fs if f.lower().endswith((".ttf", ".otf", ".ttc"))]
    for n in names:
        if not n or "/" in n or "\\" in n:      # a path that does not exist is not fuzzy-matched
            continue
        key = _norm(Path(n).stem if n.lower().endswith((".ttf", ".otf", ".ttc")) else n)
        exact = [f for f in files if _norm(f.stem) == key]
        if exact:
            return str(sorted(exact, key=lambda f: len(str(f)))[0]), dirs
        sub = [f for f in files if key in _norm(f.stem)]
        if sub:
            return str(sorted(sub, key=lambda f: (len(f.stem), str(f)))[0]), dirs
    return None, dirs


def load_font(names, size, required=False):
    """PIL font from the first found name; PIL's built-in font if none (unless required)."""
    from PIL import ImageFont
    p, dirs = find_font(names)
    if p:
        return ImageFont.truetype(p, size), p
    if required:
        raise DirectorError(f"font not found: {', '.join(n for n in names if n)}; searched: "
                            + "; ".join(str(d) for d in dirs) + " (pass --font PATH or set libraries.fonts_dir)")
    try:
        return ImageFont.load_default(size=size), None   # Pillow >= 10.1 scales the default font
    except TypeError:
        return ImageFont.load_default(), None


# --------------------------------------------------------------------------- outputs
def versioned(path):
    """name.ext -> name_v02.ext, name_v03.ext ... first free one."""
    p = Path(path)
    m = re.match(r"^(.*)_v(\d{2,})$", p.stem)
    base, n = (m.group(1), int(m.group(2))) if m else (p.stem, 1)
    while True:
        n += 1
        c = p.with_name(f"{base}_v{n:02d}{p.suffix}")
        if not c.exists():
            return c


def out_path(path, force=False, version=False):
    """Never overwrite: existing file -> error, or next _vNN with version=True, or overwrite with force=True."""
    p = Path(path)
    if p.exists() and not force:
        if version:
            return versioned(p)
        raise DirectorError(f"output exists: {p} (use --force to overwrite, or pick another name)")
    if not p.parent.exists():
        raise DirectorError(f"output folder does not exist: {p.parent}")
    return p


def require_file(path, what="input"):
    p = Path(path).expanduser()
    if not p.is_file():
        raise DirectorError(f"{what} not found: {path}")
    return p


def load_json(path, what="JSON"):
    p = require_file(path, what)
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise DirectorError(f"{what} {path} is not valid JSON: line {e.lineno} col {e.colno}: {e.msg}")


def atomic_write(path, text):
    p = Path(path)
    tmp = p.with_name(f".{p.name}.tmp{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, p)


# --------------------------------------------------------------------------- summary
def summary():
    prof = load_profile()
    lib, lib_src = library_dir(prof or {})
    return {
        "os": SYSTEM, "python": platform.python_version(), "skill_dir": str(SKILL_DIR),
        "home": str(director_home()), "profile": str(profile_path()) if prof is not None else None,
        "library": str(lib) if lib else None, "library_source": lib_src,
        "tools": {t: tool(t, prof or {}) for t in ("ffmpeg", "ffprobe", "node", "npm", "npx", "curl", "blender")},
        "font_dirs": [str(d) for d in font_dirs(prof or {}) if d.is_dir()],
        "secrets": {k: secret_source(k) for k in ("ELEVENLABS_API_KEY",)},
    }


def _cli():
    ap = argparse.ArgumentParser(description="Show how director resolves paths, tools, fonts and secrets on this machine.")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("show", help="print resolved configuration"); s.add_argument("--json", action="store_true")
    f = sub.add_parser("font", help="find a font file"); f.add_argument("name", nargs="+")
    a = ap.parse_args()
    if a.cmd == "font":
        p, dirs = find_font([" ".join(a.name)])
        if not p:
            die("font not found: " + ", ".join(a.name) + "; searched: " + "; ".join(str(d) for d in dirs), 1)
        print(p); return
    s = summary()
    if a.cmd == "show" and not a.json:
        for k, v in s.items():
            print(f"{k:15} {json.dumps(v) if isinstance(v, (dict, list)) else v}")
    else:
        print(json.dumps(s, indent=1))


cfg = sys.modules[__name__]

if __name__ == "__main__":
    main_guard(_cli)
