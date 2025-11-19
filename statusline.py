#!/usr/bin/env python3
"""
Claude Code Statusline
Shows: Model | Git | Context % Used | Time | Cost
"""
import json
import sys
import os
import re
import subprocess
from pathlib import Path


def abbrev_model(display_name: str, model_id: str) -> str:
    """Abbreviate model name (Sonnet 4.5 -> S4.5)"""
    base = (display_name or "").strip()
    letter = base[0].upper() if base else "M"

    # Extract version from display_name
    match = re.search(r"(\d+(?:\.\d+)*)", base)
    ver = match.group(1) if match else ""

    return f"{letter}{ver}" if ver else letter


def git_branch_or_none() -> str | None:
    """Get current git branch"""
    try:
        subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )
        result = subprocess.run(
            ["git", "branch", "--show-current"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip() or None
    except Exception:
        return None


def get_tokens_from_transcript(path: str) -> int:
    """Get last usage from transcript JSONL"""
    try:
        p = Path(path).expanduser()
        if not p.exists():
            return 0

        with open(p, 'r') as f:
            lines = f.readlines()

        for line in reversed(lines):
            if not line.strip():
                continue

            try:
                obj = json.loads(line)

                # Look for usage
                if 'message' in obj and 'usage' in obj['message']:
                    usage = obj['message']['usage']
                elif 'usage' in obj:
                    usage = obj['usage']
                else:
                    continue

                # Calculate total tokens
                if usage and 'input_tokens' in usage:
                    input_tokens = usage.get('input_tokens', 0)
                    cache_creation = usage.get('cache_creation_input_tokens', 0)
                    cache_read = usage.get('cache_read_input_tokens', 0)
                    return input_tokens + cache_creation + cache_read

            except json.JSONDecodeError:
                continue

        return 0
    except Exception:
        return 0


def get_session_time(duration_ms: int) -> str:
    """Calculate session time from cost.total_duration_ms"""
    elapsed_seconds = duration_ms // 1000

    if elapsed_seconds < 3600:
        minutes = elapsed_seconds // 60
        seconds = elapsed_seconds % 60
        return f"⏱ {minutes:02d}:{seconds:02d}"
    else:
        hours = elapsed_seconds // 3600
        remaining = elapsed_seconds % 3600
        minutes = remaining // 60
        seconds = remaining % 60
        return f"⏱ {hours}:{minutes:02d}:{seconds:02d}"


def main():
    try:
        data = json.load(sys.stdin)

        # Model
        model_display = data.get("model", {}).get("display_name", "")
        model_id = data.get("model", {}).get("id", "")
        model_abbr = abbrev_model(model_display, model_id)

        # Git
        cwd = data.get("workspace", {}).get("current_dir", "") or os.getcwd()
        original_cwd = os.getcwd()
        try:
            if cwd:
                os.chdir(cwd)
            branch = git_branch_or_none()
        finally:
            os.chdir(original_cwd)

        # Tokens
        transcript_path = data.get("transcript_path", "")
        used_tokens = get_tokens_from_transcript(transcript_path)

        # Detect 1M models
        if "1m" in model_id.lower():
            max_tokens = 1000000
        else:
            max_tokens = 200000

        # Add autocompact buffer (45k) to show total occupation like /context
        total_occupied = used_tokens + 45000

        # Percentage with 1 decimal place
        pct = min(99.9, round(100 * total_occupied / max_tokens, 1)) if max_tokens > 0 else 0.0

        # Time
        duration_ms = data.get("cost", {}).get("total_duration_ms", 0)
        session_time = get_session_time(duration_ms)

        # Cost
        total_cost = data.get("cost", {}).get("total_cost_usd", 0)

        # Build statusline
        parts = [model_abbr]
        if branch:
            parts.append(f"git:{branch}")
        parts.append(f"ctx {pct:.1f}%")
        parts.append(session_time)
        parts.append(f"${total_cost:.2f}")

        print("   —   ".join(parts))

    except Exception:
        print("Claude Code")


if __name__ == "__main__":
    main()
