#!/usr/bin/env python3
"""Companion skills: third-party skills director can install for the user, straight from their authors.

  python3 companions.py list [--json]                 what exists, licence, commercial use, installed or not
  python3 companions.py show <name>                   author, licence, what it needs, notes (tell the user this)
  python3 companions.py install <name> [...]          dry run: prints what WOULD be fetched and where
  python3 companions.py install <name> [...] --yes    really fetch (after the user's yes in the chat)
        [--accept-noncommercial]                      required for a noncommercial-only companion
        [--force]                                     replace a folder that director did not install
  python3 companions.py status [--json]               installed companions vs. pinned versions

Nothing is bundled: each companion is fetched from its author's repository at the commit pinned in companions.json
(the version that was checked), keeps its own LICENSE, and is used under the author's terms. Director never presents
a companion as its own work. Skills go to $DIRECTOR_SKILLS_DIR, else ~/.claude/skills.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError, SKILL_DIR  # noqa: E402

MARKER = ".director-companion.json"


def manifest():
    return json.loads((SKILL_DIR / "companions.json").read_text(encoding="utf-8"))["companions"]


def skills_dir():
    return Path(os.environ.get("DIRECTOR_SKILLS_DIR") or Path.home() / ".claude" / "skills").expanduser()


def find(name):
    for c in manifest():
        if c["name"] == name:
            return c
    raise DirectorError(f"unknown companion '{name}' (known: {', '.join(c['name'] for c in manifest())})")


def state(c):
    d = skills_dir() / c["name"]
    if not d.exists():
        return "not installed", None
    m = d / MARKER
    if not m.exists():
        return "installed (not by director)", None
    info = json.loads(m.read_text())
    return ("installed" if info.get("commit") == c["commit"] else "installed, other version"), info


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        raise DirectorError(f"git {args[0]} failed: {r.stderr.strip()[:300]}")
    return r.stdout.strip()


def fetch(c, work):
    """Fetch only the pinned commit and only the skill's folder."""
    git("init", "-q", str(work))
    git("remote", "add", "origin", c["repo"], cwd=work)
    if c["skill_path"] not in (".", ""):
        git("sparse-checkout", "set", "--no-cone", "/" + c["skill_path"].strip("/") + "/", "/LICENSE", cwd=work)
    git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", c["commit"], cwd=work)
    git("checkout", "-q", "FETCH_HEAD", cwd=work)
    head = git("rev-parse", "HEAD", cwd=work)
    if head != c["commit"]:
        raise DirectorError(f"{c['name']}: got commit {head}, expected the pinned {c['commit']}")
    return work / c["skill_path"]


def install_one(c, a):
    dest = skills_dir() / c["name"]
    st, _ = state(c)
    if not c["commercial"] and not a.accept_noncommercial:
        raise DirectorError(f"{c['name']} is {c['licence']} (noncommercial only): tell the user, and only with their yes "
                            "add --accept-noncommercial")
    if st == "installed (not by director)" and not a.force:
        print(f"skip {c['name']}: {dest} exists and was not installed by director (--force replaces it)")
        return
    if not a.yes:
        print(f"would fetch {c['repo']} @ {c['commit'][:12]} ({c['skill_path']}) -> {dest}  [{c['licence']}]")
        return
    with tempfile.TemporaryDirectory(prefix="director-companion-") as tmp:
        src = fetch(c, Path(tmp) / "repo")
        if not (src / "LICENSE").exists() and not (Path(tmp) / "repo" / "LICENSE").exists():
            raise DirectorError(f"{c['name']}: no LICENSE in the fetched copy; not installing")
        stage = Path(tmp) / "stage"
        skip = {(src / e).resolve() for e in c.get("exclude", [])}       # paths relative to the skill folder
        def ignore(d, names):
            return [n for n in names if n == ".git" or (Path(d) / n).resolve() in skip]
        shutil.copytree(src, stage, ignore=ignore)
        if not (stage / "LICENSE").exists():                       # skill lives in a subfolder: keep the author's licence with it
            shutil.copy2(Path(tmp) / "repo" / "LICENSE", stage / "LICENSE")
        if c.get("wrapper"):                                        # repo has no SKILL.md: director's own wrapper, labelled as such
            shutil.copy2(SKILL_DIR / c["wrapper"], stage / "SKILL.md")
        (stage / MARKER).write_text(json.dumps({"name": c["name"], "repo": c["repo"], "commit": c["commit"],
                                                "licence": c["licence"], "author": c["author"],
                                                "wrapper_by_director": bool(c.get("wrapper"))}, indent=1))
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(stage, dest)
    print(f"installed {c['name']} -> {dest}  ({c['licence']}, by {c['author']})")
    for n in c.get("needs", []):
        print(f"  needs: {n}")
    if c.get("notes"):
        print(f"  note: {c['notes']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("show"); p.add_argument("name")
    p = sub.add_parser("install"); p.add_argument("names", nargs="+")
    p.add_argument("--yes", action="store_true", help="really fetch (after the user's yes)")
    p.add_argument("--accept-noncommercial", action="store_true"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("status"); p.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.cmd in ("list", "status"):
        rows = []
        for c in manifest():
            st, info = state(c)
            rows.append({"name": c["name"], "state": st, "licence": c["licence"], "commercial": c["commercial"],
                         "author": c["author"], "what": c["what"], "route": c["route"]})
        if a.json:
            print(json.dumps(rows, indent=1, ensure_ascii=False)); return
        for r in rows:
            com = "commercial ok" if r["commercial"] else "NONCOMMERCIAL ONLY"
            print(f"{r['name']:<24} {r['state']:<28} {com:<19} {r['licence']}")
            if a.cmd == "list":
                print(f"{'':<24} {r['what']}\n{'':<24} by {r['author']}")
        return
    if a.cmd == "show":
        c = find(a.name)
        for k in ("name", "what", "author", "repo", "commit", "licence", "route"):
            print(f"{k:<9} {c[k]}")
        print("commercial", "yes" if c["commercial"] else "NO (noncommercial only)")
        for n in c.get("needs", []):
            print(f"needs     {n}")
        if c.get("notes"):
            print(f"notes     {c['notes']}")
        return
    if shutil.which("git") is None:
        raise DirectorError("git is needed to fetch companions")
    for n in a.names:
        install_one(find(n), a)
    if not a.yes:
        print("dry run: nothing fetched. Tell the user what each one is and its licence, wait for a yes, then add --yes.")


if __name__ == "__main__":
    config.main_guard(main)
