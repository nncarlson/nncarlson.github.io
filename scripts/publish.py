"""Build a registered Sphinx manual or add a completed build to the site."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tomllib
from html import escape
from pathlib import Path

PROJECTS = tomllib.loads(Path("projects.toml").read_text())
SITE = Path("site")


def check_version(version):
    if version != "dev" and not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", version):
        raise SystemExit("Expected dev or a release tag such as v1.0.0")
    return version


def destination(project, version):
    if version == "dev":
        return SITE / "preview" / project / version
    return SITE / project / version


def build(config, version, work):
    source = work / "source"
    url = "https://github.com/" + config["repository"] + ".git"
    ref = config["branch"] if version == "dev" else version
    subprocess.run(["git", "clone", "--depth=1", "--branch", ref, url, source], check=True)
    if version != "dev":
        subprocess.run(["git", "-C", source, "show-ref", "--verify", "refs/tags/" + ref],
                       check=True)
    revision = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"],
                                       text=True).strip()
    docs = source / config["docs"]
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", docs / "requirements.txt"],
                   check=True)
    subprocess.run([sys.executable, "-m", "sphinx", "-W", "-b", "html",
                    "-d", work / "doctrees", docs, work / "html"], check=True)
    (work / "html" / "revision.txt").write_text(revision + "\n")


def add_selector(directory):
    """Link the shared assets once when archiving a Furo manual."""
    assets = ('<link rel="stylesheet" href="/versions.css">\n'
              '<script defer src="/versions.js"></script>\n')
    for page in directory.rglob("*.html"):
        html = page.read_text()
        if 'class="sidebar-brand"' in html and assets not in html:
            page.write_text(html.replace("</head>", assets + "</head>", 1))


def refresh_index():
    sections = []
    versions = {}
    for key, config in PROJECTS.items():
        base = SITE / key
        releases = [p.name for p in base.glob("v*") if (p / "index.html").is_file()
                    and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", p.name)]
        releases.sort(key=lambda v: tuple(map(int, v[1:].split("."))), reverse=True)
        links = []
        entries = []
        if releases:
            latest = releases[0]
            (base / "index.html").write_text(
                f'<!doctype html><meta charset="utf-8"><title>{escape(config["name"])}</title>'
                f'<meta http-equiv="refresh" content="0; url={latest}/">'
                f'<a href="{latest}/">Latest release ({latest})</a>\n')
            for version in releases:
                label = version[1:] + (" (latest stable)" if version == latest else "")
                entries.append({"label": label, "path": f"/{key}/{version}/"})
            links.extend(f'<a href="{key}/{v}/">{v}</a>' for v in releases)
        dev = destination(key, "dev")
        if (dev / "index.html").is_file():
            links.append(f'<a href="{dev.relative_to(SITE)}/">Development preview</a>')
            entries.insert(0, {"label": f'Development ({config["branch"]})',
                               "path": f"/{dev.relative_to(SITE)}/"})
        if links:
            versions[key] = entries
            sections.append(f'<h2>{escape(config["name"])}</h2>\n<p>{" · ".join(links)}</p>')
    (SITE / "versions.json").write_text(json.dumps(versions, indent=2) + "\n")
    (SITE / "index.html").write_text("""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Scientific software documentation</title>
<style>
body { font: 1.1rem/1.55 system-ui,sans-serif; max-width: 48rem; margin: 8vh auto;
       padding: 0 1.5rem; color: #1e3043; background: #fafbfc }
h1 { line-height: 1.2; letter-spacing: -.03em }
h2 { border-top: 1px solid #ccd6dc; padding-top: 1em; margin-bottom: 0 }
p { margin-top: .4em } a { color: #00655c; text-underline-offset: .2em }
</style></head><body><main>
<h1>Scientific software documentation</h1>
""" + "\n".join(sections) + "\n</main></body></html>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "publish"])
    parser.add_argument("project", choices=PROJECTS)
    parser.add_argument("version", type=check_version)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    dest = destination(args.project, args.version)
    if args.version != "dev" and dest.exists():
        raise SystemExit(f"Release already published at {dest}")
    if args.action == "build":
        build(PROJECTS[args.project], args.version, args.work)
        return
    html = args.work / "html"
    if not (html / "index.html").is_file() or any(p.is_symlink() for p in html.rglob("*")):
        raise SystemExit("Expected a static site with index.html and no symbolic links")
    if dest.exists():
        shutil.rmtree(dest)  # Only development previews can be replaced.
    shutil.copytree(html, dest)
    add_selector(dest)
    refresh_index()


if __name__ == "__main__":
    main()
