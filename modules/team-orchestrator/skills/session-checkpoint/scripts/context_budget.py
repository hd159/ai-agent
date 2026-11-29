#!/usr/bin/env python3
"""Decide whether the current Antigravity prompt has reached the context budget."""

from __future__ import annotations

import argparse
from collections.abc import Iterable
import json
from pathlib import Path
import sys


CONTEXT_BUDGET = 150_000


def prompt_tokens(usage: object, cache_read: str, cache_write: str) -> int | None:
    if not isinstance(usage, dict):
        return None
    counts = (usage.get("input_tokens"), usage.get(cache_read, 0), usage.get(cache_write, 0))
    if any(type(count) is not int or count < 0 for count in counts):
        return None
    return sum(counts)


def transcript_tokens(lines: Iterable[str]) -> int | None:
    current = None
    for line in lines:
        try:
            step = json.loads(line)
        except ValueError:
            continue
        if not isinstance(step, dict):
            continue
        if step.get("type") == "CHECKPOINT":
            # The last pre-compaction prompt no longer describes this session.
            current = None
        elif step.get("type") == "PLANNER_RESPONSE":
            tokens = prompt_tokens(step, "cache_read_tokens", "cache_write_tokens")
            if tokens is not None:
                current = tokens
    return current


def statusline_tokens(payload: object) -> int | None:
    window = payload.get("context_window") if isinstance(payload, dict) else None
    usage = window.get("current_usage") if isinstance(window, dict) else None
    return prompt_tokens(usage, "cache_read_input_tokens", "cache_creation_input_tokens")


def budget_action(tokens: int | None) -> str:
    if tokens is None:
        return "unknown"
    if tokens >= CONTEXT_BUDGET:
        return "checkpoint-and-compact"
    return "continue"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--transcript", type=Path, help="Transcript JSONL for the current session")
    source.add_argument("--statusline", action="store_true", help="Read current status-line JSON from stdin")
    args = parser.parse_args()

    tokens = None
    try:
        if args.transcript is not None:
            with args.transcript.open(encoding="utf-8-sig") as transcript:
                tokens = transcript_tokens(transcript)
        else:
            tokens = statusline_tokens(json.load(sys.stdin))
    except (OSError, ValueError):
        pass

    print(json.dumps({
        "context_tokens": tokens,
        "threshold_tokens": CONTEXT_BUDGET,
        "action": budget_action(tokens),
    }))


if __name__ == "__main__":
    main()
