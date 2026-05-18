"""
SIGNAL DECK FUTURES — CLI

Run a one-shot analysis from the terminal. Useful for cron jobs or quick checks.

Usage:
    python cli.py                              # default: MES, full analysis
    python cli.py --instrument ES
    python cli.py --instrument CL --question "I'm long crude at 103.05, what's my plan?"
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

ROOT = Path(__file__).parent
SYSTEM_PROMPT_PATH = ROOT / "prompts" / "system_prompt.md"
MODEL = os.getenv("SIGNAL_DECK_MODEL", "gpt-4.1")


def main() -> int:
    parser = argparse.ArgumentParser(description="SIGNAL DECK FUTURES — CLI")
    parser.add_argument(
        "--instrument",
        default="MES",
        help="Instrument symbol (MES, ES, NQ, CL, etc.). Default: MES",
    )
    parser.add_argument(
        "--question",
        default="Run the full 6-step analysis and give me today's signal.",
        help="Optional extra context for the analysis.",
    )
    parser.add_argument(
        "--model",
        default=MODEL,
        help=f"OpenAI model to use. Default: {MODEL}",
    )
    args = parser.parse_args()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print(
            "ERROR: OPENAI_API_KEY is not set. Copy .env.example to .env and add your key.",
            file=sys.stderr,
        )
        return 1

    if not SYSTEM_PROMPT_PATH.exists():
        print(f"ERROR: system prompt not found at {SYSTEM_PROMPT_PATH}", file=sys.stderr)
        return 1

    system_prompt = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    client = OpenAI(api_key=api_key)

    user_message = (
        f"Instrument: {args.instrument}\n\n"
        f"User question: {args.question}\n\n"
        "Execute the full 6-step analysis framework now. "
        "Use web_search for every data point. Output the signal in the exact format "
        "specified in the system prompt."
    )

    print(f"▸ Running SIGNAL DECK FUTURES on {args.instrument} (model: {args.model})...\n")

    response = client.responses.create(
        model=args.model,
        instructions=system_prompt,
        input=user_message,
        tools=[{"type": "web_search"}],
    )

    print(response.output_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
