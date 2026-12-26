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


def check_art(readme):
    """Reject broken inline drawings and missing motion alternatives in CI."""
    import base64
    import xml.etree.ElementTree as ET

    issues = []
    if readme.count("<details>") != readme.count("</details>"):
        issues.append("Unclosed project gallery")
    for alt in re.findall(r"!\[([^\]]*)\]\(", readme):
        if not alt.strip():
            issues.append("Missing gallery description")
    for path in (ROOT / "assets/edition").glob("*.svg"):
        svg = path.read_text(encoding="utf-8")
        root = ET.fromstring(svg)
        if not root.findtext("{*}title") or path.stat().st_size > 150 * 1024:
            issues.append(f"{path.name}: missing title or over 150 KiB")
        ids = [node.attrib["id"] for node in root.iter() if "id" in node.attrib]
        if len(ids) != len(set(ids)):
            issues.append(f"{path.name}: duplicate ids")
        for node in root.iter():
            ref = node.get("href", "")
            if ref.startswith("data:image/webp;base64,"):
                data = base64.b64decode(ref.split(",", 1)[1], validate=True)
                if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
                    issues.append(f"{path.name}: invalid screenshot")
            elif ref and (not ref.startswith("#") or ref[1:] not in ids):
                issues.append(f"{path.name}: unexpected image or glyph reference")
        if "@keyframes" in svg:
            still = path.with_name(path.stem + "-still.svg")
            if still.name not in readme or not still.exists() or "@keyframes" in still.read_text(encoding="utf-8"):
                issues.append(f"{path.name}: provide a still version")
    return issues


def main():
    problems = []
    tracked = set(subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines())
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    problems.extend(check_art(readme))
    # The banner and introduction should still work after any project is retired.
    import xml.etree.ElementTree as ET
    identity = {"introduction": re.sub(r'width="100%"', "", readme.split("[**Portfolio**]", 1)[0])}
    for base in ("hero", "hero-narrow", "edition/cover", "edition/cover-mobile"):
        for suffix in ("", "-still"):
            path = ROOT / "assets" / (base + suffix + ".svg")
            identity[path.name] = ET.parse(path).findtext("{*}title") or ""
    for label, copy in identity.items():
        if any(field not in copy for field in ("Data Engineering", "Data Analytics", "Business Intelligence")):
            problems.append(f"{label}: missing career disciplines")
        if re.search(r"WWI|Wide World Importers|Meridian|FinSight|Al Farouk|revenue|[%$]", copy, re.I):
            problems.append(f"{label}: move project or employer details to their section")
    import ast
    tree = ast.parse((ROOT / "scripts/edition.py").read_text(encoding="utf8"))
    for component in tree.body:
        if isinstance(component, ast.FunctionDef) and component.name in {"cover", "pipeline"}:
            if any(isinstance(node, ast.Name) and node.id == "DATA" for node in ast.walk(component)):
                problems.append(f"{component.name} must be independent of chart data")
    for old, current in (("hero", "cover"), ("hero-narrow", "cover-mobile")):
        for suffix in (".svg", "-still.svg"):
            if (ROOT / "assets" / (old + suffix)).read_bytes() != (ROOT / "assets/edition" / (current + suffix)).read_bytes():
                problems.append(f"Rebuild both versions of {current}{suffix}")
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
