#!/usr/bin/env python3
"""
Convert a Claude Code session transcript (.jsonl) into a readable Markdown file
containing just your messages and Claude's replies.

Usage:
    python3 cc_transcript.py SESSION.jsonl              # prints to stdout
    python3 cc_transcript.py SESSION.jsonl -o chat.md   # writes a file
    python3 cc_transcript.py SESSION.jsonl --tools      # also note tool calls
    python3 cc_transcript.py --latest -o chat.md        # newest session for $PWD

Transcripts live in ~/.claude/projects/<cwd-with-slashes-as-dashes>/<uuid>.jsonl
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

# Wrappers Claude Code puts around slash commands, hooks, reminders, etc.
NOISE_TAGS = re.compile(
    r"<(command-name|command-message|command-args|local-command-stdout|"
    r"local-command-stderr|system-reminder|user-prompt-submit-hook)>.*?</\1>",
    re.DOTALL,
)

# Rough secret patterns. This is a safety net, NOT a guarantee: review before committing.
SECRET_PATTERNS = [
    re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{30,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.DOTALL),
]


def redact(text: str) -> str:
    for pat in SECRET_PATTERNS:
        text = pat.sub("[REDACTED]", text)
    return text


def summarise_tool(block: dict) -> str:
    name = block.get("name", "tool")
    inp = block.get("input") or {}
    detail = (
        inp.get("command")
        or inp.get("file_path")
        or inp.get("path")
        or inp.get("pattern")
        or inp.get("url")
        or inp.get("description")
        or ""
    )
    detail = str(detail).strip().splitlines()[0][:120] if detail else ""
    return f"*[{name}{': ' + detail if detail else ''}]*"


def extract(entry: dict, include_tools: bool):
    """Return (role, text) for a transcript line, or None to skip it."""
    if entry.get("type") not in ("user", "assistant"):
        return None
    if entry.get("isMeta") or entry.get("isSidechain"):
        return None

    msg = entry.get("message") or {}
    role = msg.get("role") or entry["type"]
    content = msg.get("content")

    parts = []
    if isinstance(content, str):
        parts.append(content)
    elif isinstance(content, list):
        for block in content:
            btype = block.get("type")
            if btype == "text":
                parts.append(block.get("text", ""))
            elif btype == "tool_use" and include_tools:
                parts.append(summarise_tool(block))
            # tool_result, thinking, images etc. are skipped

    text = NOISE_TAGS.sub("", "\n\n".join(parts)).strip()
    if not text or text.startswith("[Request interrupted"):
        return None
    return role, text


def convert(path: Path, include_tools: bool) -> str:
    turns = []  # list of [role, [texts]]
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            got = extract(entry, include_tools)
            if not got:
                continue
            role, text = got
            # Assistant replies are often split across several lines; merge them.
            if turns and turns[-1][0] == role:
                turns[-1][1].append(text)
            else:
                turns.append([role, [text]])

    out = [f"# Claude Code session `{path.stem}`\n"]
    for role, texts in turns:
        heading = "## You" if role == "user" else "## Claude"
        out.append(f"{heading}\n\n" + "\n\n".join(texts) + "\n")
    return redact("\n".join(out))


def latest_for_cwd() -> Path:
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.getcwd())
    folder = config / "projects" / slug
    files = sorted(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    if not files:
        sys.exit(f"No transcripts found in {folder}")
    return files[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcript", nargs="?", type=Path, help="path to a session .jsonl")
    ap.add_argument("--latest", action="store_true", help="use the newest session for the current directory")
    ap.add_argument("--tools", action="store_true", help="include one-line notes of tool calls")
    ap.add_argument("-o", "--output", type=Path, help="write to this file instead of stdout")
    args = ap.parse_args()

    if args.latest:
        path = latest_for_cwd()
    elif args.transcript:
        path = args.transcript
    else:
        ap.error("give a transcript path or --latest")

    md = convert(path, args.tools)
    if args.output:
        args.output.write_text(md, encoding="utf-8")
        print(f"Wrote {args.output} from {path}", file=sys.stderr)
    else:
        sys.stdout.write(md)


if __name__ == "__main__":
    main()