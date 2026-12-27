"""Check the repository's files. Python 3.9 or later; nothing to install.

    python3 scripts/check.py

Each discussion form must be named for a category slug listed in docs/SETUP.md, use only labels
that SETUP creates, ask which guide the post is about, and require the house rules; the corrections
log must have a section for each guide and keep its columns; links must be https://. A problem is
printed and the program exits with status 1.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMS = {"corrections", "q-a", "teaching", "general"}
DISCUSSIONS = "https://github.com/nicholaskarlson/stats-ideas/discussions"
COLUMNS = ["Reported", "In version", "Where", "What was wrong", "Fixed in", "Thanks to"]
# the two guides that share this repository: (title as the forms give it, title in CORRECTIONS.md, page)
GUIDES = [
    ("Chance First (Part 1)", "Chance First: Probability and Statistics from High School Algebra",
     "https://nekpress.ca/chance-first/"),
    ("Undergraduate Statistics, a Second Course (Part 2)",
     "Undergraduate Statistics, a Second Course: Research Design, Regression, ANOVA, and Rank Methods from High School Algebra",
     "https://nekpress.ca/second-course/"),
]


def asks_guide(where: str, body: str) -> list[str]:
    m = re.search(r"  - type: dropdown\n    id: guide\n(.*?)(?=\n  - type:|\Z)", body, re.S)
    if not m:
        return [f"{where}: must ask which guide (a dropdown with id: guide)"]
    out = [f"{where}: the guide dropdown lacks \"{g}\"" for g, _, _ in GUIDES if f'- "{g}"' not in m.group(1)]
    if "required: true" not in m.group(1):
        out.append(f"{where}: the guide dropdown must be required")
    return out
REQUIRED = [
    "README.md", "LICENSE", "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "CORRECTIONS.md",
    "docs/WHY_GITHUB.md", "docs/SETUP.md", ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/error.yml", ".github/workflows/check.yml",
]


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def check_files() -> list[str]:
    return [f"{rel} is missing" for rel in REQUIRED if not (ROOT / rel).is_file()]


def check_forms() -> list[str]:
    out = []
    setup = text("docs/SETUP.md")
    m = re.search(r"for l in ([a-z \-]+); do gh label create", setup)
    labels = set(m.group(1).split()) if m else set()
    if not labels:
        out.append("docs/SETUP.md: the label command is missing")
    folder = ROOT / ".github/DISCUSSION_TEMPLATE"
    found = {f.stem for f in folder.glob("*.yml")}
    if found != FORMS:
        out.append(f"discussion forms are {sorted(found)}, expected {sorted(FORMS)}")
    for f in sorted(folder.glob("*.yml")):
        where = f".github/DISCUSSION_TEMPLATE/{f.name}"
        body = f.read_text(encoding="utf-8")
        if f"`{f.stem}`" not in setup:
            out.append(f"{where}: docs/SETUP.md does not name the slug `{f.stem}`")
        if "\t" in body:
            out.append(f"{where}: has a tab; YAML needs spaces")
        keys = set(re.findall(r"^([a-z_]+):", body, re.M))
        if not keys <= {"title", "labels", "body"} or "body" not in keys:
            out.append(f"{where}: top-level keys are {sorted(keys)}; use title, labels and body")
        for label in re.findall(r'^labels: \[(.*)\]$', body, re.M):
            for name in re.findall(r'"([^"]+)"', label):
                if name not in labels:
                    out.append(f"{where}: label '{name}' is not created in docs/SETUP.md")
        ids = re.findall(r"^\s+id: (\S+)$", body, re.M)
        if len(ids) != len(set(ids)):
            out.append(f"{where}: an id is used twice")
        if not re.search(r"I have read the house rules \(CODE_OF_CONDUCT\.md\)\.\n\s+required: true", body):
            out.append(f"{where}: must require the house rules checkbox")
        out += asks_guide(where, body)
    out += asks_guide(".github/ISSUE_TEMPLATE/error.yml", text(".github/ISSUE_TEMPLATE/error.yml"))
    config = text(".github/ISSUE_TEMPLATE/config.yml")
    if "blank_issues_enabled: false" not in config or DISCUSSIONS not in config:
        out.append(".github/ISSUE_TEMPLATE/config.yml: blank issues must be off, with a link to Discussions")
    return out


def check_corrections() -> list[str]:
    out = []
    log = text("CORRECTIONS.md")
    sections = re.split(r"^## ", log, flags=re.M)[1:]
    titles = [sec.split("\n", 1)[0].strip() for sec in sections]
    if titles != [t for _, t, _ in GUIDES]:
        out.append(f"CORRECTIONS.md: sections are {titles}, expected one for each guide, in order")
    for sec, (_, title, page) in zip(sections, GUIDES):
        if f"The guide's page: {page}" not in sec:
            out.append(f"CORRECTIONS.md, {title[:30]}...: must give the guide's page, {page}")
        rows = [line for line in sec.splitlines() if line.startswith("|")]
        if not rows:
            out.append(f"CORRECTIONS.md, {title[:30]}...: the table is missing")
            continue
        header = [c.strip() for c in rows[0].strip("|").split("|")]
        if header != COLUMNS:
            out.append(f"CORRECTIONS.md, {title[:30]}...: columns are {header}, expected {COLUMNS}")
        for n, row in enumerate(rows[2:], start=1):
            cells = [c.strip() for c in row.strip("|").split("|")]
            if len(cells) != len(COLUMNS):
                out.append(f"CORRECTIONS.md, {title[:30]}... row {n}: {len(cells)} cells, expected {len(COLUMNS)}")
                continue
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cells[0]):
                out.append(f"CORRECTIONS.md, {title[:30]}... row {n}: Reported should be a date, YYYY-MM-DD")
            for col in (1, 4):
                if cells[col] and not re.fullmatch(r"\d+\.\d+(\.\d+)?", cells[col]):
                    out.append(f"CORRECTIONS.md, {title[:30]}... row {n}: {COLUMNS[col]} should be a version such as 1.1")
    return out


def check_text() -> list[str]:
    out = []
    files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and p.suffix in {".md", ".yml", ""}]
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        body = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"http://\S+", body):
            out.append(f"{rel}: insecure link {m.group(0)}")
        if p.suffix == ".md" and re.search(r"\bAP\b", body):
            out.append(f"{rel}: names AP; this repository does not")
        if re.search(r"BY-NC|NonCommercial|non-commercial", body):
            out.append(f"{rel}: the guides and this repository are CC BY 4.0, not non-commercial")
    for _, title, page in GUIDES:
        if page not in text("README.md"):
            out.append(f"README.md: must link the page of {title[:30]}..., {page}")
        if page not in text("docs/SETUP.md"):
            out.append(f"docs/SETUP.md: the welcome post must give {page}")
    return out


def main() -> int:
    problems = check_files()
    if not problems:
        problems = check_forms() + check_corrections() + check_text()
    for line in problems:
        print(line)
    if problems:
        print(f"STATS_IDEAS_CHECK_FAILED {len(problems)} problems")
        return 1
    print(f"STATS_IDEAS_CHECK_OK forms={len(FORMS)} guides={len(GUIDES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
