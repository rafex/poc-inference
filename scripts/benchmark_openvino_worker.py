#!/usr/bin/env python3
"""Load OpenVINO once and emit JSON generation metrics for benchmark.py."""

import json
from pathlib import Path
import sys
import time

import openvino_genai as ov_genai


def main() -> None:
    model, prompt = sys.argv[1], sys.argv[2]
    token_count, runs, warmup = map(int, sys.argv[3:6])
    pipeline = ov_genai.LLMPipeline(model, "CPU", GGUF_READER="FRONTEND")
    for index in range(warmup + runs):
        start = time.perf_counter()
        pipeline.generate(prompt, max_new_tokens=token_count, ignore_eos=True, do_sample=False)
        wall_seconds = time.perf_counter() - start
        if index >= warmup:
            print(json.dumps({"tokens": token_count, "seconds": wall_seconds,
                              "tokens_per_second": token_count / wall_seconds}))


if __name__ == "__main__":
    main()
