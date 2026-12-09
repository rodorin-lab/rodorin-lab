#!/usr/bin/env python3
"""Refresh public-only profile visuals. No private repository or runtime data."""
import argparse
import html
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OWNER = "rodorin-lab"
API = "https://api.github.com/users/" + OWNER + "/repos?type=owner&sort=pushed&per_page=15"
def esc(value):
    return html.escape(str(value), quote=True)

def write(path, content):
    target = ROOT / path
    if not target.exists() or target.read_text(encoding="utf-8") != content:
        target.write_text(content, encoding="utf-8")

def frame(height, title, subtitle, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="%s" viewBox="0 0 1100 %s" role="img" aria-label="%s">' %
            (height, height, esc(title)) +
            '<rect width="1100" height="%s" rx="18" fill="#0a1224"/>' % height +
            '<g font-family="ui-monospace,Consolas,monospace"><text x="30" y="40" font-size="24" font-weight="bold" fill="#e9f5ff">%s</text>' % esc(title) +
            '<text x="30" y="63" font-size="13" fill="#a4b6d0">%s</text>' % esc(subtitle) +
            body + '</g></svg>\n')

def radar_svg(repos):
    cards = []
    public = [r for r in repos if r.get("private") is False and r.get("owner", {}).get("login") == OWNER and r.get("name") != OWNER]
    for i, r in enumerate(public[:8]):
        x, y = 30 + (i % 2) * 535, 84 + (i // 2) * 60
        name = esc(r["name"][:44])
        metadata = esc("★ %s  |  PUSH %s" % (r.get("stargazers_count", 0), str(r.get("pushed_at", ""))[:10]))
        cards.append(f'<rect x="{x}" y="{y}" width="505" height="48" rx="7" fill="#121e35" stroke="#35536e"/>'
                     f'<circle cx="{x+15}" cy="{y+16}" r="4" fill="#42f8df"/>'
                     f'<text x="{x+27}" y="{y+20}" font-size="15" fill="#cfe8ff">{name}</text>'
                     f'<text x="{x+27}" y="{y+37}" font-size="11" fill="#a4b6d0">{metadata}</text>')
    if not cards:
        raise ValueError("No public owned repositories; retaining previous radar")
    return frame(350, "NEURAL RADAR / PUBLIC PROJECTS", "GitHub API / latest push / profile repository excluded", "".join(cards))

def familia_svg(data):
    cards = []
    agents = data["agents"]
    if not 1 <= len(agents) <= 12:
        raise ValueError("Expected 1 to 12 public agent entries")
    for i, (name, role, report) in enumerate(agents):
        x, y = 28 + (i % 4) * 263, 82 + (i // 4) * 105
        cards.append(f'<rect x="{x}" y="{y}" width="247" height="91" rx="9" fill="#171d36" stroke="#805eb5"/>'
                     f'<text x="{x+13}" y="{y+27}" font-size="12" fill="#c4a0ff">NODE / {i+1:02}</text>'
                     f'<text x="{x+13}" y="{y+54}" font-size="22" font-weight="bold" fill="#f4edff">{esc(name[:18])}</text>'
                     f'<text x="{x+13}" y="{y+75}" font-size="13" fill="#b5c8e5">{esc(role[:27])}</text>')
    height = 95 + ((len(agents)+3)//4)*105
    return frame(height, "AI FAMILIA / RESEARCH NETWORK", "Curated roles / " + str(data["updated"]) + " / not live status", "".join(cards))

def benchmark_svg(data):
    records = data["benchmarks"]
    if not records:
        raise ValueError("Missing benchmarks")
    if any(not (0 < r["tokens_per_second"] < 100000 and 0 < r["comparison_tokens_per_second"] < 100000) for r in records):
        raise ValueError("Invalid benchmark value")
    maximum = max(max(r["tokens_per_second"], r["comparison_tokens_per_second"]) for r in records) * 1.08
    body = []
    for i, r in enumerate(records):
        y = 87 + 74*i
        a, b = r["tokens_per_second"], r["comparison_tokens_per_second"]
        body.append(f'<text x="30" y="{y+15}" font-size="15" fill="#edf3ff">{esc(r["test"][:25])}</text>'
                    f'<rect x="260" y="{y}" width="{a/maximum*685:.1f}" height="18" rx="4" fill="#29e8d7"/>'
                    f'<rect x="260" y="{y+25}" width="{b/maximum*685:.1f}" height="18" rx="4" fill="#8079be"/>'
                    f'<text x="965" y="{y+14}" font-size="15" fill="#29e8d7">{a:.2f}</text>'
                    f'<text x="965" y="{y+39}" font-size="15" fill="#b7b1eb">{b:.2f}</text>')
    return frame(112+74*len(records), "LOCAL OVERDRIVE / GENERATION", "Cyan: Lucebox / purple: llama.cpp / tok/s / owner-reported", "".join(body))

def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

def check():
    for p in (ROOT / "assets").glob("command-v2-*.svg"):
        ET.parse(p)
    a = load("docs/agents.json")
    assert all(len(r) == 3 and all(isinstance(s, str) for s in r) for r in a["agents"])
    ET.fromstring(familia_svg(a))
    b = load("profile-data/lab-benchmarks.json")
    ET.fromstring(benchmark_svg(b))
    fake = {"private":False,"owner":{"login":OWNER},"name":"a&b","stargazers_count":0,"pushed_at":"2026-12-09"}
    secret = dict(fake, private=True, name="PRIVATE-MUST-NOT-APPEAR")
    sample = radar_svg([fake, secret])
    ET.fromstring(sample)
    assert "a&amp;b" in sample and "PRIVATE-MUST-NOT-APPEAR" not in sample
    page = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
    assert scripts
    for script in scripts:
        subprocess.run(["node", "--check"], input=script, text=True, check=True)
    for script_path in (ROOT / "docs").glob("*.js"):
        subprocess.run(["node", "--check", str(script_path)], check=True)
    for path in re.findall(r'(?:src|href)="([^":/#]+\.(?:js|css))"', page):
        assert (ROOT / "docs" / path).is_file(), path
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for path in re.findall(r'(?:src="|\]\()\./([^"\)]+)', readme):
        assert (ROOT / path).is_file(), path
    print("PASS: SVG/XML, datasets, private filtering, portal JS syntax, relative README assets")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        check()
        return
    data = load("profile-data/lab-benchmarks.json")
    write("assets/command-v2-benchmark.svg", benchmark_svg(data))
    write("docs/benchmarks.json", (ROOT / "profile-data/lab-benchmarks.json").read_text(encoding="utf-8"))
    write("assets/command-v2-familia.svg", familia_svg(load("docs/agents.json")))
    request = urllib.request.Request(API, headers={"Accept":"application/vnd.github+json","User-Agent":"holoverse-public-profile"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            repos = json.load(response)
        if not isinstance(repos, list):
            raise ValueError("Unexpected API payload")
        write("assets/command-v2-radar.svg", radar_svg(repos))
    except (OSError, ValueError, KeyError) as error:
        print("Radar unavailable; preserving previous snapshot:", type(error).__name__)
    check()

if __name__ == "__main__":
    main()
