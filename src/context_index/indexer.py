import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from context_index.paths import RULES_DIR
from context_index import tokens

REPO_BY_STEM = {
    "cursor-context-kit": "cursor-context-kit",
    "context-index": "shared",
    "context-map": "shared",
}

GENERIC_GLOBS = {"src", "tests", "models", "alerts", "lib", "bin", "scripts", "docs"}
STATUS_KEYS = ("superseded", "historical", "not-started", "local", "shipped")
TICKET_PREFIX = "CE"

@dataclass
class Section:
    file: str
    heading: str
    body: str
    repo: str
    status: str | None
    tickets: list[str] = field(default_factory=list)
    always_apply: bool = False

def parse_front_matter(text):
    meta, body = {}, text
    if text.startswith("---"):
        parts = text.split("---",2)
        if len(parts) == 3:
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    key, _, value = line.partition(":")
                    meta[key.strip()] = value.strip()
            body = parts[2]
    return meta, body

def repo_for(filename, globs):
    stem = filename[: -len(".mdc")]
    if stem in REPO_BY_STEM:
        return REPO_BY_STEM[stem]
    words = {g.strip().strip("*./") for g in globs.split(",")} if globs else set()
    candidates = [w for w in words if w and w not in GENERIC_GLOBS]
    return candidates[0] if len(candidates) == 1 else "shared"
    
def split_sections(filename, text):
    meta, body = parse_front_matter(text)
    repo = repo_for(filename, meta.get("globs",""))
    status_text = (meta.get("description","") + " " + body[:200]).lower()
    status = next((s for s in STATUS_KEYS if s in status_text),None)
    tickets = sorted(set(re.findall(rf"{re.escape(TICKET_PREFIX)}-\d+", body)))

    sections, heading, buffer = [], "", []
    in_fence = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and re.match(r"^#{1,6}\s+", line):
            chunk = "\n".join(buffer).strip()
            if chunk:
                sections.append(Section(
                    filename, heading or "{intro}", chunk, repo, status, tickets,
                    always_apply=meta.get("alwaysApply" == "true"),
                ))
            heading, buffer = line.lstrip("#").strip(), []
        else:
            buffer.append(line)
    chunk = "\n".join(buffer).strip()
    if chunk:
        sections.append(Section(
            filename, heading or "{intro}", chunk, repo, status, tickets,
            always_apply=meta.get("alwaysApply") == "true",
        ))
    
    seen = {}
    for section in sections:
        seen[section.heading] = seen.get(section.heading, 0) + 1
        if seen[section.heading] > 1:
            section.heading = f"{section.heading} ({seen[section.heading]})"
    return sections

def chunk_text(text, max_tokens=600, overlap=50):
    pieces = tokens.tokens_of(text)
    if len(pieces) <= max_tokens:
        return [text]
    windows, start = [], 0
    while start < len(pieces):
        windows.append(tokens.decode(pieces[start : start + max_tokens]))
        if start + max_tokens >= len(pieces):
            break
        start += max_tokens - overlap
    return windows
    

def scan(rules_dir=None):
    rules_dir = Path(rules_dir or RULES_DIR)
    files, sections, chunk_count = 0, [], 0
    sorted_rules = sorted(rules_dir.glob("*.mdc"))
    for path in sorted_rules:
        files += 1
        splitted_sections = split_sections(path.name, path.read_text(encoding="utf-8"))
        for section in splitted_sections:
            chunk_count += len(chunk_text(section.body))
            sections.append(section)

    return files, sections, chunk_count