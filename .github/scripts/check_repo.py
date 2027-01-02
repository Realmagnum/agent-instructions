#!/usr/bin/env python3
"""Mechanical checks for this repository (stdlib only).

    python .github/scripts/check_repo.py [--repo-description TEXT]

Repeats the parts of the README pre-commit checklist a script can judge:
  links      every relative Markdown link and anchor resolves
  symmetry   en/ and ru/ carry the same files, case IDs, stars, and rule bullets
  counts     README badges and tree comments match checks.md; so does the repo description
  privacy    no personal profile paths or non-documentation IPs in tracked files

Only git-tracked files are read, so a local git-ignored USER.md never counts against you.
"""
from __future__ import annotations

import argparse
import ipaddress
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANGS = ("en", "ru")
# The writing skill is named per language; every other file mirrors 1:1 across en/ and ru/.
RU_TO_EN = {"skills/clear-ru-tech/SKILL.md": "skills/clear-tech-writing/SKILL.md"}
DOC_NETS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
PLACEHOLDER_USERS = {"demo", "example", "user", "runner"}

LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")  # matches the outer link of a badge too
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
CASE_ROW = re.compile(r"^\| `([A-Z]+)(\d+)( ?★)?` \|", re.M)
REMINDER_ROW = re.compile(r"^\| `([a-z-]+)` \|", re.M)
WIN_PROFILE = re.compile(r"[A-Za-z]:\\Users\\(?!<name>\\)[^\\/:*?\"<>|\r\n]+\\")
UNIX_PROFILE = re.compile(r"/(?:Users|home)/(?!<name>/)([A-Za-z0-9._-]+)/")
IPV4 = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")

failures: list[str] = []


def fail(check: str, where: str, message: str) -> None:
    failures.append(f"FAIL {check}: {where}: {message}")


def tracked_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    return [ROOT / line for line in out.splitlines() if line]


def text_of(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def outside_fences(line_by_line: list[str]) -> list[tuple[int, str]]:
    """(line number, text) for lines not inside ``` fences."""
    fenced, rows = False, []
    for number, line in enumerate(line_by_line, 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            rows.append((number, line))
    return rows


def slug(heading: str) -> str:
    """GitHub-style anchor: lowercase, punctuation dropped, spaces to hyphens."""
    heading = re.sub(r"`([^`]*)`", r"\1", heading)
    heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def anchors(path: Path) -> set[str]:
    seen: Counter = Counter()
    found = set()
    for _, line in outside_fences(text_of(path).splitlines()):
        m = HEADING.match(line)
        if not m:
            continue
        base = slug(m.group(1))
        found.add(base if not seen[base] else f"{base}-{seen[base]}")
        seen[base] += 1
    return found


def check_links(files: list[Path]) -> tuple[int, int]:
    links = anchors_checked = 0
    for path in files:
        if path.suffix != ".md":
            continue
        for number, line in outside_fences(text_of(path).splitlines()):
            for m in LINK.finditer(line):
                target = m.group(1)
                if re.match(r"[a-z][a-z0-9+.-]*:", target):
                    continue  # http(s):, mailto:, ...
                links += 1
                where = f"{rel(path)}:{number}"
                file_part, _, anchor = target.partition("#")
                dest = path if not file_part else (path.parent / file_part).resolve()
                if not dest.exists():
                    fail("links", where, f"dangling link {target}")
                    continue
                if anchor and dest.suffix == ".md":
                    anchors_checked += 1
                    if anchor not in anchors(dest):
                        fail("links", where, f"no heading for #{anchor} in {dest.name}")
    return links, anchors_checked


def case_ids(path: Path) -> tuple[set[str], set[str]]:
    rows = CASE_ROW.findall(text_of(path))
    ids = [f"{letter}{number}" for letter, number, _ in rows]
    stars = {f"{letter}{number}" for letter, number, star in rows if star}
    return set(ids), stars


def frontmatter_keys(path: Path) -> tuple[set[str], str]:
    text = text_of(path)
    if not text.startswith("---"):
        return set(), ""
    block = text.split("---", 2)[1]
    keys = {line.split(":", 1)[0].strip() for line in block.splitlines() if ":" in line and not line.startswith(" ")}
    name = re.search(r"^name:\s*(\S+)", block, re.M)
    return keys, name.group(1) if name else ""


def check_symmetry(files: list[Path]) -> int:
    by_lang = {lang: sorted(rel(p)[len(lang) + 1:] for p in files if rel(p).startswith(lang + "/")) for lang in LANGS}
    mirrored = [RU_TO_EN.get(p, p) for p in by_lang["ru"]]
    if mirrored != by_lang["en"]:
        fail("symmetry", "en/ vs ru/", f"file sets differ: {set(mirrored) ^ set(by_lang['en'])}")

    for rel_path in ("global/AGENTS.md", "global/AGENTS.compact.md"):
        shapes = [(len(re.findall(r"^- ", text_of(ROOT / lang / rel_path), re.M)),
                   len(re.findall(r"^## ", text_of(ROOT / lang / rel_path), re.M))) for lang in LANGS]
        if shapes[0] != shapes[1]:
            fail("symmetry", rel_path, f"bullet/heading counts differ: en={shapes[0]} ru={shapes[1]}")

    en_ids, en_stars = case_ids(ROOT / "en/checks.md")
    ru_ids, ru_stars = case_ids(ROOT / "ru/checks.md")
    if en_ids != ru_ids:
        fail("symmetry", "checks.md", f"case IDs differ: {en_ids ^ ru_ids}")
    if en_stars != ru_stars:
        fail("symmetry", "checks.md", f"smoke (★) sets differ: {en_stars ^ ru_stars}")
    for lang in LANGS:
        ids = CASE_ROW.findall(text_of(ROOT / lang / "checks.md"))
        dupes = [f"{l}{n}" for l, n, _ in ids if [f"{a}{b}" for a, b, _ in ids].count(f"{l}{n}") > 1]
        if dupes:
            fail("symmetry", f"{lang}/checks.md", f"duplicate case IDs {sorted(set(dupes))}")

    en_rem = set(REMINDER_ROW.findall(text_of(ROOT / "en/prompts/runtime-reminders.md")))
    ru_rem = set(REMINDER_ROW.findall(text_of(ROOT / "ru/prompts/runtime-reminders.md")))
    if en_rem != ru_rem:
        fail("symmetry", "runtime-reminders.md", f"reminder IDs differ: {en_rem ^ ru_rem}")

    steps = [len(re.findall(r"^\d+\. ", text_of(ROOT / lang / "evaluation.md"), re.M)) for lang in LANGS]
    if steps[0] != steps[1]:
        fail("symmetry", "evaluation.md", f"step counts differ: en={steps[0]} ru={steps[1]}")

    for ru_path in by_lang["ru"]:
        if not (ru_path.startswith("agents/") or ru_path.endswith("SKILL.md")):
            continue
        en_path = RU_TO_EN.get(ru_path, ru_path)
        ru_keys, ru_name = frontmatter_keys(ROOT / "ru" / ru_path)
        en_keys, en_name = frontmatter_keys(ROOT / "en" / en_path)
        # Aliased skills carry a language-specific name by design.
        if ru_keys != en_keys or (ru_path not in RU_TO_EN and ru_name != en_name):
            fail("symmetry", ru_path, f"frontmatter differs from en/{en_path}")
    return len(by_lang["en"])


def check_counts(files: list[Path], case_count: int, stars: int, description: str | None) -> None:
    patterns = {
        "README.md": [r"Checks: (\d+) Scenarios", r"Verification-(\d+)_Scenarios", r"# (\d+) scenarios"],
        "README_RU.md": [r"Проверки: (\d+) кейс", r"Проверки-(\d+)_кейс", r"# (\d+) кейс"],
    }
    for name, regs in patterns.items():
        text = text_of(ROOT / name)
        for reg in regs:
            m = re.search(reg, text)
            if not m:
                fail("counts", name, f"expected a number matching `{reg}`")
            elif int(m.group(1)) != case_count:
                fail("counts", name, f"`{reg}` says {m.group(1)}, checks.md has {case_count}")
        smoke = re.search(r"\((\d+)(?: ★ smoke| со знаком ★)", text)
        if not smoke or int(smoke.group(1)) != stars:
            fail("counts", name, f"smoke count {smoke and smoke.group(1)} != {stars} starred cases")

    for lang in LANGS:
        text = text_of(ROOT / lang / "checks.md")
        intro = text.split("\n## 1.")[0]
        listed = set(re.findall(r"\b([A-Z]\d+)\b", intro))
        _, expected = case_ids(ROOT / lang / "checks.md")
        if listed != expected:
            fail("counts", f"{lang}/checks.md", f"intro lists {sorted(listed ^ expected)} differently from the ★ rows")

    if description:
        m = re.search(r"(\d+) checks", description)
        if m and int(m.group(1)) != case_count:
            fail("counts", "repo description", f"says {m.group(1)} checks, checks.md has {case_count}")


def check_privacy(files: list[Path]) -> None:
    for path in files:
        try:
            text = text_of(path)
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            where = f"{rel(path)}:{number}"
            if WIN_PROFILE.search(line):
                fail("privacy", where, "Windows profile path with a real user name")
            for user in UNIX_PROFILE.findall(line):
                if user not in PLACEHOLDER_USERS:
                    fail("privacy", where, f"/home|Users path with user {user!r}")
            for literal in IPV4.findall(line):
                ip = ipaddress.ip_address(literal)
                if not any(ip in net for net in DOC_NETS) and not (ip.is_loopback or ip.is_unspecified):
                    fail("privacy", where, f"IP {literal} outside documentation ranges")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo-description", default=None, help="GitHub repo description to check against checks.md")
    args = parser.parse_args()

    files = tracked_files()
    links, anchors_checked = check_links(files)
    mirrored = check_symmetry(files)
    ids, stars = case_ids(ROOT / "en/checks.md")
    check_counts(files, len(ids), len(stars), args.repo_description)
    check_privacy(files)

    for line in failures:
        print(line)
    print(f"{'FAIL' if failures else 'OK'}: {len(files)} tracked files, {links} links ({anchors_checked} anchored), "
          f"{mirrored} files mirrored, {len(ids)} cases ({len(stars)} smoke), "
          f"{len(failures)} problem(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
