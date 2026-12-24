"""Check the repository's files. Python 3.9 or later; nothing to install.

    python3 scripts/check.py

Each discussion form must be named for a category slug listed in docs/SETUP.md, use only labels
that SETUP creates, and require the house rules; the corrections log must keep its columns; links
must be https://. A problem is printed and the program exits with status 1.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMS = {"corrections", "q-a", "teaching", "general"}
DISCUSSIONS = "https://github.com/nicholaskarlson/stats-ideas/discussions"
COLUMNS = ["Reported", "In version", "Where", "What was wrong", "Fixed in", "Thanks to"]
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
    config = text(".github/ISSUE_TEMPLATE/config.yml")
    if "blank_issues_enabled: false" not in config or DISCUSSIONS not in config:
        out.append(".github/ISSUE_TEMPLATE/config.yml: blank issues must be off, with a link to Discussions")
    return out


def check_corrections() -> list[str]:
    out = []
    rows = [line for line in text("CORRECTIONS.md").splitlines() if line.startswith("|")]
    if not rows:
        return ["CORRECTIONS.md: the table is missing"]
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    if header != COLUMNS:
        out.append(f"CORRECTIONS.md: columns are {header}, expected {COLUMNS}")
    for n, row in enumerate(rows[2:], start=1):
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) != len(COLUMNS):
            out.append(f"CORRECTIONS.md row {n}: {len(cells)} cells, expected {len(COLUMNS)}")
            continue
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cells[0]):
            out.append(f"CORRECTIONS.md row {n}: Reported should be a date, YYYY-MM-DD")
        for col in (1, 4):
            if cells[col] and not re.fullmatch(r"\d+\.\d+(\.\d+)?", cells[col]):
                out.append(f"CORRECTIONS.md row {n}: {COLUMNS[col]} should be a version such as 1.1")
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
    if "https://nekpress.ca/chance-first/" not in text("README.md"):
        out.append("README.md: must link the guide's page, https://nekpress.ca/chance-first/")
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
    print(f"STATS_IDEAS_CHECK_OK forms={len(FORMS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
