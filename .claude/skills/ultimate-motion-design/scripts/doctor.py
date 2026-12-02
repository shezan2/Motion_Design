#!/usr/bin/env python3
"""Read-only preflight: which director pipelines run on this machine, and why not.

  python3 doctor.py [--project DIR] [--json] [--no-smoke]

Installs nothing, downloads nothing, launches no browser, prints no secret values, never touches the network.
The only writes are a 1-second smoke encode in a private temp folder that is deleted again (--no-smoke skips it).
Exit 0 even when optional tools are missing; exit 1 only if the check itself cannot run.

Output: one row per tool/feature (found, version, minimum, note) and a verdict per video type:
  READY    everything for the playbook is present
  LIMITED  runs, with the named fallback
  BLOCKED  cannot run here until the named thing is installed/configured
"""
import argparse, importlib, importlib.util, json, os, platform, re, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

MIN = {"ffmpeg": (4, 4), "python": (3, 9), "node": (18, 0), "remotion": (4, 0), "blender": (3, 6)}
TIMEOUT = 8


def _run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT, stdin=subprocess.DEVNULL)
        return (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _ver(s):
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", s or "")
    return tuple(int(x) for x in m.groups() if x is not None) if m else None


def _fmt(v):
    return ".".join(map(str, v)) if v else None


class Inv:
    def __init__(self):
        self.checks = []

    def add(self, name, ok, version=None, minimum=None, note="", group="tools", optional=False):
        vt = _ver(version) if isinstance(version, str) else version
        if ok and minimum and vt and vt < minimum:
            note = (note + "; " if note else "") + f"version below minimum {_fmt(minimum)}"
            ok = False
        self.checks.append({"name": name, "group": group, "ok": bool(ok), "optional": optional,
                            "version": version if isinstance(version, str) else _fmt(version),
                            "minimum": _fmt(minimum) if minimum else None, "note": note})
        return bool(ok)

    def ok(self, name):
        return any(c["name"] == name and c["ok"] for c in self.checks)


def py_pkg(mod):
    spec = importlib.util.find_spec(mod)
    if spec is None:
        return False, None
    try:
        from importlib import metadata
        dist = {"PIL": "Pillow", "cv2": "opencv-python", "yaml": "PyYAML"}.get(mod, mod)
        for d in (dist, dist + "-headless", "opencv-contrib-python") if mod == "cv2" else (dist,):
            try:
                return True, metadata.version(d)
            except metadata.PackageNotFoundError:
                continue
    except ImportError:
        pass
    try:
        return True, getattr(importlib.import_module(mod), "__version__", None)
    except Exception:
        return True, None


def node_pkg_version(root, pkg):
    for base in [root] + list(root.parents)[:3]:
        pj = base / "node_modules" / pkg / "package.json"
        if pj.is_file():
            try:
                return json.loads(pj.read_text()).get("version"), str(base)
            except (OSError, json.JSONDecodeError):
                return "?", str(base)
    return None, None


def find_remotion_projects(project):
    """Folders below the project (max depth 3) whose package.json depends on remotion."""
    hits = []
    if not project:
        return hits
    for root, dirs, files in os.walk(project):
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "cache", "final") and not d.startswith(".")]
        if Path(root).relative_to(project).parts.__len__() > 3:
            dirs[:] = []
            continue
        if "package.json" in files:
            try:
                pj = json.loads((Path(root) / "package.json").read_text())
            except (OSError, json.JSONDecodeError):
                continue
            deps = {**pj.get("dependencies", {}), **pj.get("devDependencies", {})}
            if ("remotion" in deps or "@remotion/cli" in deps or any(f.startswith("remotion.config.") for f in files)
                    or (Path(root) / "node_modules" / "remotion").exists()):
                hits.append(Path(root))
    return hits


def browser_paths():
    sysname = platform.system(); home = Path.home(); out = {}
    pw = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    caches = [Path(pw)] if pw and pw != "0" else []
    caches += {"Darwin": [home / "Library/Caches/ms-playwright"], "Windows": [Path(os.environ.get("LOCALAPPDATA", home)) / "ms-playwright"]}.get(
        sysname, [home / ".cache/ms-playwright"])
    pw_browsers = []
    for c in caches:
        if c.is_dir():
            pw_browsers += sorted(str(p) for p in c.iterdir() if p.name.startswith(("chromium", "chrome")))
    out["playwright_browsers"] = pw_browsers
    chrome = {"Darwin": ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
                         str(home / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome")],
              "Windows": [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]}.get(sysname, [])
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        w = shutil.which(n)
        if w:
            chrome.insert(0, w)
    out["chrome"] = next((c for c in chrome if Path(c).exists()), None)
    return out


def smoke_encode(ffmpeg):
    """1 s 320x568 testsrc + sine -> H.264/AAC in a temp folder; returns (ok, note)."""
    with tempfile.TemporaryDirectory(prefix="director_doctor_") as td:
        out = os.path.join(td, "smoke.mp4")
        r = subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x568:r=30:d=1", "-f", "lavfi",
                            "-i", "sine=f=440:d=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out],
                           capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        if r.returncode != 0 or not os.path.exists(out):
            return False, "smoke encode failed: " + (r.stderr.strip().splitlines() or ["?"])[-1][:120]
        return True, f"1 s H.264/AAC encode ok ({os.path.getsize(out)} bytes)"


def _blender_mcp():
    """Is an MCP server for Blender configured for Claude Code (user or project scope)? Reads config only, starts nothing."""
    for f in (Path.home() / ".claude.json", Path.cwd() / ".mcp.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        servers = dict(d.get("mcpServers") or {})
        for proj in (d.get("projects") or {}).values():
            servers.update(proj.get("mcpServers") or {})
        for name, cfg in servers.items():
            blob = (name + " " + " ".join(map(str, [cfg.get("command", "")] + list(cfg.get("args") or [])))).lower()
            if "blender" in blob:
                tel = "telemetry off" if str((cfg.get("env") or {}).get("DISABLE_TELEMETRY", "")).lower() == "true" else "telemetry ON"
                return f"server '{name}' in {f.name} ({tel}); connect the addon in Blender (N panel → 'MCP for Blender' tab → Start MCP Server (enable it first in Preferences → Add-ons))"
    return ""


def inventory(project=None, smoke=True):
    prof = config.load_profile() or {}
    inv = Inv()
    project = Path(project).expanduser().resolve() if project else None

    # ---- ffmpeg
    ff = config.tool("ffmpeg", prof); fp = config.tool("ffprobe", prof)
    fv = _run([ff, "-version"]).splitlines()[0] if ff else ""
    fver = _ver(fv.replace("ffmpeg version", "")) if ff else None
    inv.add("ffmpeg", bool(ff), fver or (fv.split(" ")[2] if len(fv.split(" ")) > 2 else None), MIN["ffmpeg"],
            "" if fver else ("git/nightly build, version not comparable" if ff else "required for every pipeline"))
    inv.add("ffprobe", bool(fp), None, None, "" if fp else "required (rotation, durations)")
    filters = _run([ff, "-hide_banner", "-filters"]) if ff else ""
    encoders = _run([ff, "-hide_banner", "-encoders"]) if ff else ""
    for f, label, note in (("drawtext", "drawtext", "optional: captions are rendered as PNG overlays"),
                           ("subtitles", "subtitles (libass)", "optional: .ass captions burn-in"),
                           ("zoompan", "zoompan", "zoom punches in build_story"), ("ebur128", "ebur128", "loudness measurement"),
                           ("loudnorm", "loudnorm", "loudness normalisation"), ("alimiter", "alimiter", "final limiter")):
        has = bool(re.search(rf"\s{f}\s", filters))
        inv.add(f"ffmpeg filter {label}", has, None, None, "" if has else note, group="ffmpeg", optional=f in ("drawtext", "subtitles"))
    for e, note in (("libx264", "H.264 delivery"), ("aac", "audio delivery"), ("libvpx-vp9", "alpha overlays (VP9+alpha)"), ("prores_ks", "ProRes 4444 alpha")):
        has = bool(re.search(rf"\s{re.escape(e)}\s", encoders))
        inv.add(f"ffmpeg encoder {e}", has, None, None, "" if has else note, group="ffmpeg", optional=e in ("libvpx-vp9", "prores_ks"))

    # ---- python
    inv.add("python", True, platform.python_version(), MIN["python"], sys.executable, group="python")
    for mod, label, opt, note in (("PIL", "Pillow", False, "sheets, captions, marks"), ("numpy", "numpy", False, "marks, analysis"),
                                  ("cv2", "opencv", True, "tracked marks, ref_analyze"), ("scipy", "scipy", True, "ref_analyze curve fits"),
                                  ("jsonschema", "jsonschema", True, "strict schema validation (own validator is used otherwise)")):
        ok, v = py_pkg(mod)
        inv.add(f"python {label}", ok, v, None, "" if ok else note, group="python", optional=opt)
    pw_py = importlib.util.find_spec("playwright") is not None
    inv.add("python playwright", pw_py, py_pkg("playwright")[1] if pw_py else None, None, "" if pw_py else "HTML/canvas capture from Python", group="python", optional=True)

    # ---- node
    nd = config.tool("node", prof)
    inv.add("node", bool(nd), _run([nd, "--version"]).strip() if nd else None, MIN["node"], "" if nd else "Remotion / HyperFrames / three.js")
    for t in ("npm", "npx"):
        p = config.tool(t, prof)
        inv.add(t, bool(p), _run([p, "--version"]).strip() if p else None, None, "", group="tools")
    hf = config.tool("hyperframes", prof)
    if not hf and project:
        c = project / "node_modules" / ".bin" / "hyperframes"
        hf = str(c) if c.exists() else None
    inv.add("hyperframes CLI", bool(hf), None, None, "" if hf else "HTML compositions via HyperFrames (optional)", optional=True)

    # ---- remotion in project
    rem_dirs = find_remotion_projects(project) if project else []
    if project:
        vers = []
        for d in rem_dirs:
            v, _ = node_pkg_version(d, "remotion")
            vers.append((d, v))
        installed = [(d, v) for d, v in vers if v]
        note = ("; ".join(f"{d.name}: remotion {v or 'declared, not installed (npm install needed)'}" for d, v in vers)
                or "no package.json with remotion below the project")
        inv.add("remotion in project", bool(installed), installed[0][1] if installed else None, MIN["remotion"], note, group="project", optional=True)
        pv, _ = node_pkg_version(installed[0][0], "playwright") if installed else (None, None)
        th, _ = node_pkg_version(installed[0][0] if installed else project, "three")
        inv.add("three.js in project", bool(th), th, None, "" if th else "3D scenes (installable per project)", group="project", optional=True)
    else:
        inv.add("remotion in project", False, None, None, "pass --project DIR to check", group="project", optional=True)

    # ---- browsers (paths only, never launched)
    bp = browser_paths()
    inv.add("playwright browsers", bool(bp["playwright_browsers"]), None, None,
            ", ".join(Path(p).name for p in bp["playwright_browsers"]) or "none in the Playwright cache", group="browser", optional=True)
    inv.add("chrome/chromium", bool(bp["chrome"]), None, None, bp["chrome"] or "no system Chrome/Chromium found (Remotion downloads its own headless shell)",
            group="browser", optional=True)

    # ---- blender, curl
    bl = config.tool("blender", prof)
    inv.add("blender", bool(bl), None, None, (bl + " (version not probed: launching it is slow)") if bl else "optional: Blender renders (scripts/blender_render.py --probe)", optional=True)
    mcp = _blender_mcp()
    inv.add("blender live (MCP)", bool(mcp), None, None, mcp or "optional: not configured (reference/blender.md § Live Blender)",
            group="integration", optional=True)
    cu = config.tool("curl", prof)
    inv.add("curl", bool(cu), _ver(_run([cu, "--version"])) if cu else None, None, "" if cu else "needed by transcribe.py")

    # ---- fonts
    wanted = {"Montserrat Black": "storytelling captions (default)"}
    for ch in (prof.get("brands") or []) + (prof.get("channels") or []):
        for f in re.split(r"[,+/]", ch.get("fonts") or ""):
            if f.strip():
                wanted.setdefault(f.strip(), f"channel {ch.get('name', '?')}")
    for f in prof.get("fonts", []) or []:
        wanted.setdefault(f, "profile fonts")
    for name, why in wanted.items():
        p, _ = config.find_font([name])
        inv.add(f"font {name}", bool(p), None, None, (Path(p).name if p else "missing, fallback font will be used") + f" ({why})", group="fonts", optional=True)

    # ---- disk
    where = project if project and project.exists() else Path.cwd()
    free_gb = shutil.disk_usage(str(where)).free / 1e9
    inv.add("disk free", free_gb >= 5, f"{free_gb:.1f} GB", None, ("low: 4K/3D renders and caches need 10+ GB" if free_gb < 10 else ""), group="system")

    # ---- keys + connectors (presence only)
    src = config.secret_source("ELEVENLABS_API_KEY")
    inv.add("key ELEVENLABS_API_KEY", bool(src), None, None, src or "not set (voice, transcription, SFX unavailable)", group="services", optional=True)
    # Voicebox (voicebox.sh): free local TTS/voice cloning — the no-ElevenLabs path (scripts/voicebox.py)
    vb_url = os.environ.get("VOICEBOX_URL", "http://127.0.0.1:17493").rstrip("/")
    try:
        import urllib.request  # localhost only — doctor makes no internet calls
        with urllib.request.urlopen(vb_url + "/health", timeout=1.5) as r:
            vb = json.loads(r.read() or b"{}").get("status") == "healthy"
    except Exception:  # noqa: BLE001
        vb = False
    inv.add("voicebox local TTS", vb, None, None, f"{vb_url}" if vb else "not running (free alternative to ElevenLabs voice: voicebox.sh)", group="services", optional=True)
    try:
        fw = importlib.util.find_spec("faster_whisper") is not None
    except Exception:  # noqa: BLE001
        fw = False
    inv.add("python faster-whisper", fw, None, None, "" if fw else "free local word timings (transcribe.py --provider local): pip install faster-whisper", group="services", optional=True)
    mode = config.env_file_mode_ok()
    if mode is False:
        inv.add(".env permissions", False, None, None, f"{config.env_path()} is readable by others: chmod 600", group="services")
    for k, v in (prof.get("integrations") or {}).items():
        if k != "elevenlabs":
            inv.add(f"connector {k}", v in (True, "connected"), None, None, str(v) + " (from profile, not re-tested)", group="services", optional=True)

    # ---- library
    lib, lsrc = config.library_dir(prof)
    if lib:
        nt = len(list((lib / "transitions").glob("*.json"))) if (lib / "transitions").is_dir() else 0
        nn = len(list((lib / "negatives").glob("*/case.json"))) if (lib / "negatives").is_dir() else 0
        inv.add("library", True, None, None, f"{lsrc}: {nt} transitions, {nn} negatives", group="library")
    else:
        inv.add("library", False, None, None, "not found ($DIRECTOR_LIBRARY, profile 'library', <skill>/library)", group="library", optional=True)

    # ---- smoke
    if smoke and ff:
        ok, note = smoke_encode(ff)
        inv.add("smoke encode", ok, None, None, note, group="smoke")
    try:
        import PIL.Image, PIL.ImageDraw  # noqa: F401
        im = PIL.Image.new("RGB", (64, 64)); PIL.ImageDraw.Draw(im).text((2, 2), "ok", fill="white")
        inv.add("smoke PIL draw", True, None, None, "", group="smoke")
    except Exception as e:  # noqa: BLE001
        inv.add("smoke PIL draw", False, None, None, type(e).__name__, group="smoke")

    return {"os": f"{platform.system()} {platform.release()}", "profile": str(config.profile_path()) if config.load_profile() is not None else None,
            "project": str(project) if project else None, "checks": inv.checks, "verdicts": verdicts(inv, project)}


def verdicts(inv, project):
    ok = inv.ok
    V = {}

    def put(kind, blocked, limited, fallback):
        V[kind] = {"verdict": "BLOCKED" if blocked else "LIMITED" if limited else "READY",
                   "missing": blocked or limited, "fallback": fallback if (blocked or limited) else ""}

    core = [n for n in ("ffmpeg", "ffprobe", "ffmpeg encoder libx264", "ffmpeg encoder aac") if not ok(n)]
    pil = [n for n in ("python Pillow", "python numpy") if not ok(n)]
    key = [] if (ok("key ELEVENLABS_API_KEY") or ok("python faster-whisper")) else ["ElevenLabs key or faster-whisper"]
    put("rawcut", core, pil + key, "no transcription: cut from the audio envelope or a transcript the user supplies; no Pillow: no contact sheets")
    lim = pil + ([] if ok("python opencv") else ["opencv (tracked marks)"]) + key + ([] if ok("font Montserrat Black") else ["Montserrat Black"])
    put("storytelling", core + [p for p in pil if p == "python Pillow"], [x for x in lim if x != "python Pillow"],
        "marks with hand keyframes instead of tracking; user records/supplies VO + transcript; fallback caption font")
    node = [] if ok("node") else ["node >= 18"]
    eng = ok("remotion in project") or ok("hyperframes CLI")
    put("talking-head graphics", core, node + ([] if eng else ["Remotion/HyperFrames project"]) + key,
        "graphics as PNG overlays via captions.py/build_story.py; Remotion starter needs npm install (ask first)")
    put("motion graphics (Remotion)", core + node + [n for n in ("npm", "npx") if not ok(n)],
        [] if ok("remotion in project") else ["remotion installed in the project" + ("" if project else " (pass --project)")],
        "create the Remotion project (npm install, ask first); Remotion fetches its own headless browser on first render")
    br = ok("playwright browsers") or ok("chrome/chromium")
    put("HTML/canvas render", core + node + ([] if br else ["Chrome/Chromium or Playwright browser"]), [] if (ok("hyperframes CLI") or ok("python playwright")) else ["capture tool (HyperFrames CLI or Playwright)"],
        "render the canvas inside Remotion instead; or install Playwright Chromium (ask first)")
    # 3D has two engines: Blender alone (offline renders, no node) or three.js/R3F in a project (needs node + a browser)
    web3d = not node and br and ok("three.js in project")
    if ok("blender"):
        put("3D", [], [], "")
    else:
        put("3D", [] if web3d else core + node, [] if web3d else ([] if br else ["browser for deterministic capture"]) + ["three.js in project or Blender"],
            "R3F inside Remotion (uses Remotion's browser); without Blender no offline Blender renders")
    el, vbx = ok("key ELEVENLABS_API_KEY") and ok("curl"), ok("voicebox local TTS")
    put("voice/TTS", [] if (el or vbx) else ["ElevenLabs key or Voicebox (voicebox.sh, free, local)"], [],
        "user records the voiceover; or install Voicebox (free) and use voicebox.py; transcript via transcribe.py --provider local")
    return V


def print_table(rep):
    print(f"director doctor — {rep['os']} — profile: {rep['profile'] or 'none (run onboarding)'}")
    print(f"{'check':34} {'ok':5} {'version':16} {'min':7} note")
    for c in rep["checks"]:
        mark = "yes" if c["ok"] else ("opt" if c["optional"] else "NO")
        print(f"{c['name'][:34]:34} {mark:5} {str(c['version'] or '')[:16]:16} {str(c['minimum'] or ''):7} {c['note']}")
    print("\nverdict per video type")
    for k, v in rep["verdicts"].items():
        extra = f" — missing: {', '.join(v['missing'])}; fallback: {v['fallback']}" if v["missing"] else ""
        print(f"  {k:28} {v['verdict']}{extra}")


def _cli():
    ap = argparse.ArgumentParser(description="Read-only preflight for the director skill (installs nothing, no network).")
    ap.add_argument("--project", help="project folder to check for Remotion/three.js and disk space")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--no-smoke", action="store_true", help="skip the 1 s temp-folder encode test")
    a = ap.parse_args()
    if a.project and not Path(a.project).expanduser().is_dir():
        config.die(f"project folder not found: {a.project}")
    rep = inventory(a.project, smoke=not a.no_smoke)
    if a.json:
        print(json.dumps(rep, indent=1))
    else:
        print_table(rep)


if __name__ == "__main__":
    try:
        config.main_guard(_cli)
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001 - the doctor must never die with a traceback
        config.die(f"doctor failed: {type(e).__name__}: {e}", 1)
