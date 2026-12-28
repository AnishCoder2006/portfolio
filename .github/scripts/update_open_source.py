"""Refresh the merged pull request lists and counts from GitHub.

Reads data/open-source.json for project names and one-line notes. A pull
request without a note is listed under its own title.
"""
import collections
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

USER = "AnishCoder2006"
ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / "data/open-source.json").read_text(encoding="utf8"))
PROJECTS, NOTES = DATA["projects"], DATA["notes"]
esc = html.escape


def load(request):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except OSError as error:
            if attempt == 2:
                raise SystemExit(f"GitHub could not be reached ({error}); keeping the current page")
            time.sleep(5)


def fetch():
    query = f"is:pr is:merged is:public author:{USER} -user:{USER}"
    items, page = [], 1
    while True:
        url = "https://api.github.com/search/issues?" + urllib.parse.urlencode({"q": query, "per_page": 100, "page": page})
        request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
        if os.environ.get("GITHUB_TOKEN"):
            request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        data = load(request)
        if data["incomplete_results"]:
            raise SystemExit("GitHub returned partial results; keeping the current page")
        items += data["items"]
        if not data["items"] or len(items) >= data["total_count"]:
            return items
        page += 1


def shape(item):
    owner, repo = item["repository_url"].split("/")[-2:]
    key = f"{owner}/{repo}#{item['number']}"
    return {"owner": owner, "repo": repo, "number": item["number"], "url": item["html_url"],
            "merged": item["pull_request"]["merged_at"], "text": NOTES.get(key, item["title"])}


def row(pr, label):
    return f'<li><a href="{esc(pr["url"])}">{esc(pr["text"])}</a><span>{label} #{pr["number"]}</span></li>'


def replace(page, blocks):
    path = ROOT / page
    text = path.read_text(encoding="utf8")
    for name, value in blocks.items():
        text, hits = re.subn(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m[1] + value + m[2], text, flags=re.S)
        if not hits:
            raise SystemExit(f"{page}: no {name} block")
    path.write_text(text, encoding="utf8", newline="\n")


prs = sorted(map(shape, fetch()), key=lambda pr: pr["merged"], reverse=True)
groups = collections.defaultdict(list)
for pr in prs:
    groups[pr["owner"]].append(pr)
if len(prs) < 28:
    raise SystemExit(f"Only {len(prs)} merged PRs found; keeping the current page")

project = lambda owner: PROJECTS.get(owner, {"name": groups[owner][0]["repo"], "about": ""})
order = sorted(groups, key=lambda o: (not project(o).get("cncf"), -len(groups[o]), project(o)["name"].lower()))
cncf = [o for o in order if project(o).get("cncf")]
counts = {"total": str(len(prs)), "projects": str(len(groups)), "cncf": str(sum(len(groups[o]) for o in cncf))}

# The newest pull request from each CNCF project, so that one busy project does not fill the list.
latest = sorted((groups[o][0] for o in cncf), key=lambda pr: pr["merged"], reverse=True)
recent = "\n" + "\n".join(row(pr, esc(project(pr["owner"])["name"])) for pr in latest[:3]) + "\n"
summary = "\n" + "\n".join(
    f'<li><a href="/open-source#{o}"><b>{esc(project(o)["name"])}</b></a><p>{esc(project(o)["summary"])}</p>'
    f'<span><strong>{len(groups[o])}</strong> merged</span></li>' for o in cncf) + "\n"
everything = "\n"
single = [o for o in order if len(groups[o]) == 1 and not project(o).get("cncf")]
for o in order:
    if o in single:
        continue
    p = project(o)
    rows = "\n".join(row(pr, esc(pr["repo"])) for pr in groups[o])
    everything += (f'<section class="project" id="{o}"><header><h3>{esc(p["name"])}</h3><p>{esc(p["about"])}</p>'
                   f'<p class="count"><strong>{len(groups[o])}</strong> merged</p></header>\n<ul class="prs">\n{rows}\n</ul></section>\n')
if single:
    rows = "\n".join(row(groups[o][0], esc(project(o)["name"])) for o in single)
    everything += (f'<section class="project"><header><h3>Also contributed to</h3><p>One pull request each</p></header>\n'
                   f'<ul class="prs">\n{rows}\n</ul></section>\n')

replace("index.html", {**counts, "recent": recent, "summary": summary})
replace("open-source.html", {**counts, "all": everything})
print(counts)
for pr in prs:
    if f"{pr['owner']}/{pr['repo']}#{pr['number']}" not in NOTES:
        print(f"::notice::{pr['url']} has no note, so its title is shown")
