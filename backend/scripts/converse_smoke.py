"""Increment 1.0 - first Bedrock Converse call from the browser IDE.

Uses the same ``BedrockConverseClient`` the agent uses, so a green run here means the app's
Bedrock path works too. Credentials come from the Studio execution role / AWS profile - never
pass keys on the command line or put them in this repo.

    cd backend
    uv run python scripts/converse_smoke.py --model-id <model-or-inference-profile-id>
    # or set SDC_BEDROCK_MODEL_ID / SDC_AWS_REGION in backend/.env and omit the flags
"""

import argparse
import sys
import time

from sdc.config import get_settings
from sdc.llm.client import BedrockConverseClient

SYSTEM = "You are a settlement operations assistant. Answer in one short sentence."
PROMPT = "What is a trade break in post-trade settlement?"


def main(argv: list[str] | None = None) -> int:
    settings = get_settings()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model-id", default=settings.bedrock_model_id)
    parser.add_argument("--region", default=settings.aws_region)
    parser.add_argument("--prompt", default=PROMPT)
    args = parser.parse_args(argv)

    if not args.model_id:
        parser.error("pass --model-id or set SDC_BEDROCK_MODEL_ID")

    client = BedrockConverseClient(args.model_id, args.region, max_tokens=200)
    started = time.perf_counter()
    resp = client.converse(SYSTEM, args.prompt)
    elapsed_ms = (time.perf_counter() - started) * 1000

    print(f"model:   {args.model_id} ({args.region})")
    print(f"latency: {elapsed_ms:.0f} ms")
    print(f"tokens:  in={resp.input_tokens} out={resp.output_tokens}")
    print(f"answer:  {resp.text.strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
