"""Checks this profile before it is published: files, alternative text and team wording. Exit code 1 means stop."""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
COUNT = r"(?:[2-9]|1[0-9]|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
PERSON = r"(?:members?|people|persons?|graduates?|teammates?|colleagues|professionals?|analysts?|engineers?|developers?|contributors?|leads)"
# We are simply a team: credit people by name and work, never by a team number or a headcount.
WORDING = [re.compile(p, re.I) for p in (rf"\bteam\s*(?:#|no\.?|number)?\s*\d+\b", rf"\bteam\s+of\s+{COUNT}\b", rf"\b{COUNT}[\s-]+(?:\w+[\s-]+){{0,2}}{PERSON}\b")]


def wording(text):
    return [m.group() for rule in WORDING for m in rule.finditer(text)]


def main():
    problems = []
    tracked = set(subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines())
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    links = re.findall(r'(?:src|srcset|href)="([^"]+)"|\]\(([^)\s]+)\)', readme)
    for target in {a or b for a, b in links}:
        if not re.match(r"https?:|mailto:|#", target) and target not in tracked:
            problems.append(f"README links to a file that is not in the repository: {target}")
    # A profile page only follows section links that use GitHub's full id
    sections = {"#user-content-" + re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in re.findall(r"(?m)^#+ (.+)$", readme)}
    problems += [f"This section link does not work on the profile page: {target}" for target in {a or b for a, b in links} if target.startswith("#") and target not in sections]
    for tag in re.findall(r"<img[^>]*>", readme):
        if 'alt="' not in tag:
            problems.append(f"Image without alternative text: {tag[:80]}")
    for name in tracked:
        if name.endswith((".md", ".svg", ".py", ".yml")) and name != "scripts/check.py":
            text = (ROOT / name).read_text(encoding="utf-8")
            if name.endswith(".svg"):
                text = " ".join(re.findall(r"<title>(.*?)</title>", text, re.S))
            problems += [f"{name}: team wording to change: {found!r}" for found in wording(text)]
    # the check itself has to work
    if not all(map(wording, ("Team 12", "a team of nine", "nine-member team", "nine data professionals"))) or wording("Our team taught 168 students in 26 sessions. 71 DAX measures, 8 pages."):
        problems.append("The wording rules no longer recognise their samples")
    print("\n".join(problems) or f"Profile check passed: {len(links)} links, {len(tracked)} files")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
