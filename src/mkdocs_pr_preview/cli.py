"""Add PR previews to an already-built main site.

GitHub Pages "GitHub Actions" source deploys one artifact that replaces the whole site,
so every deploy must contain main + every active preview. `build` does the previews part:
for each open same-repo PR with the preview label, build its head branch into <site>/<slug>/.
"""
import argparse
import json
import os
import shlex
import subprocess
import tempfile
from pathlib import Path

from .slug import slugify


def run(cmd, **kw):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, **kw)


def open_previews(label: str):
    out = subprocess.run(
        ["gh", "pr", "list", "--state", "open", "--label", label, "--limit", "200",
         "--json", "number,headRefName,isCrossRepository"],
        check=True, capture_output=True, text=True).stdout
    # fork PRs run untrusted code at build time: skip
    return [p for p in json.loads(out) if not p["isCrossRepository"]]


def build(args):
    site = Path(args.site_dir).resolve()
    site.mkdir(parents=True, exist_ok=True)
    seen = {}
    for pr in open_previews(args.label):
        slug = slugify(pr["headRefName"])
        if slug in seen:
            print(f"skip PR #{pr['number']}: slug {slug!r} already used by #{seen[slug]}")
            continue
        seen[slug] = pr["number"]
        run(["git", "fetch", "origin", f"pull/{pr['number']}/head"])
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp) / "pr"
            run(["git", "worktree", "add", "--detach", str(wt), "FETCH_HEAD"])
            try:
                env = {**os.environ, "GITHUB_HEAD_REF": pr["headRefName"]}
                run([*shlex.split(args.build_cmd), "-d", str(site / slug)], cwd=wt, env=env)
            finally:
                run(["git", "worktree", "remove", "--force", str(wt)])
    print("previews:", ", ".join(f"/{s}/ (#{n})" for s, n in seen.items()) or "none")


def main():
    p = argparse.ArgumentParser(prog="mkdocs-pr-preview")
    sub = p.add_subparsers(dest="action", required=True)
    b = sub.add_parser("build", help="build open preview PRs into <site-dir>/<slug>/")
    b.add_argument("--site-dir", default="site")
    b.add_argument("--label", default="preview")
    b.add_argument("--build-cmd", default="mkdocs build", help='e.g. "properdocs build"')
    b.set_defaults(fn=build)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
