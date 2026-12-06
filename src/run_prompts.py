"""Run every prompting strategy on every paper pair and save the JSON outputs.

Usage:
    python src/run_prompts.py                       # all strategies, all pairs
    python src/run_prompts.py --strategy zero_shot  # one strategy
    python src/run_prompts.py --model llama-3.3-70b-versatile

Needs GROQ_API_KEY in the environment or in a .env file in the repo root.
Outputs go to outputs/<model>/<strategy>/<pair_id>.json.
"""

import argparse
import json
import os
import re
import time
from pathlib import Path

from groq import Groq

from prompts import CONFLICT_TYPES, STRATEGIES

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = "openai/gpt-oss-20b"  # the model used in the course notebooks


def load_env() -> None:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"'))


def parse_json(text: str) -> dict:
    """Parse the model reply; fall back to the outermost {...} if there is extra text."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def call_model(client: Groq, model: str, messages: list[dict]) -> tuple[dict, str]:
    last_error = None
    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,
                seed=42,
                response_format={"type": "json_object"},
            )
            raw = resp.choices[0].message.content
            return parse_json(raw), raw
        except Exception as e:  # rate limits or a malformed JSON reply: retry
            last_error = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"model call failed after 3 attempts: {last_error}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--strategy", choices=list(STRATEGIES), action="append",
                        help="run only this strategy (can be repeated)")
    args = parser.parse_args()

    load_env()
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    pairs = json.loads((ROOT / "data" / "pairs.json").read_text(encoding="utf-8"))
    strategies = args.strategy or list(STRATEGIES)
    model_dir = args.model.replace("/", "_")

    for name in strategies:
        for pair in pairs:
            pid = pair["pair_id"]
            text_a = (ROOT / "data" / "abstracts" / f"{pid}_a.txt").read_text(encoding="utf-8")
            text_b = (ROOT / "data" / "abstracts" / f"{pid}_b.txt").read_text(encoding="utf-8")
            messages = STRATEGIES[name](text_a, text_b)
            answer, raw = call_model(client, args.model, messages)

            if answer.get("conflict_type") not in CONFLICT_TYPES:
                print(f"  warning: {pid}/{name} returned unknown type {answer.get('conflict_type')!r}")

            out = ROOT / "outputs" / model_dir / name / f"{pid}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            record = {"pair_id": pid, "strategy": name, "model": args.model, **answer}
            out.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"{name:10s} {pid}: {answer.get('conflict_type')}")


if __name__ == "__main__":
    main()
