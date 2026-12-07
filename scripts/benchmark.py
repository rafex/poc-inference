#!/usr/bin/env python3
"""Repeatable local inference benchmark for llama.cpp, OpenVINO and optional llama2.c."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PREFIX = Path(os.environ.get("INFERENCE_PREFIX", Path.home() / ".local/share/poc-inference")).expanduser().absolute()
OPENVINO_PYTHON = PREFIX / "openvino/venv/bin/python"
LLAMA2_TOKENIZER = PREFIX / "llama2.c/current/share/tokenizer.bin"
PROMPT_DEFAULT = "Di hola en una frase corta."


def llama_cpp_bench(model: Path, prompt: str, tokens: int, runs: int, warmup: int) -> dict:
    binary = shutil.which("llama-cli") or str(PREFIX / "llama.cpp/current/bin/llama-cli")
    if not Path(binary).is_file():
        raise RuntimeError("No encuentro llama-cli; instala llama.cpp o ejecuta post-install")
    command = [binary, "-m", str(model), "-p", prompt, "-n", str(tokens), "-c", "512",
               "--temp", "0", "--ignore-eos", "--no-display-prompt", "--simple-io", "--single-turn"]
    rates = []
    for index in range(warmup + runs):
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"llama.cpp falló:\n{result.stderr[-1800:]}")
        output = result.stdout + "\n" + result.stderr
        match = re.search(r"Generation:\s*([0-9.]+)\s*t/s", output)
        if not match:
            match = re.search(r"([0-9.]+)\s+tokens per second", output)
        if not match:
            raise RuntimeError("llama.cpp no reportó tokens/s; salida final:\n" + output[-1200:])
        if index >= warmup:
            rates.append(float(match.group(1)))
    return {"engine": "llama.cpp", "model": str(model), "tokens_per_second": rates,
            "median_tokens_per_second": statistics.median(rates), "runs": runs, "warmup": warmup}


def openvino_bench(model: Path, prompt: str, tokens: int, runs: int, warmup: int) -> dict:
    if not OPENVINO_PYTHON.is_file():
        raise RuntimeError("OpenVINO no está instalado; ejecuta just openvino-install")
    worker = ROOT / "scripts/benchmark_openvino_worker.py"
    result = subprocess.run([str(OPENVINO_PYTHON), str(worker), str(model), prompt,
                             str(tokens), str(runs), str(warmup)], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"OpenVINO falló:\n{result.stderr[-1800:]}")
    rows = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
    rates = [float(row["tokens_per_second"]) for row in rows if row.get("tokens_per_second")]
    if len(rates) != runs:
        raise RuntimeError(f"OpenVINO devolvió {len(rates)} mediciones; se esperaban {runs}.\n{result.stdout}\n{result.stderr}")
    return {"engine": "OpenVINO GenAI CPU", "model": str(model), "tokens_per_second": rates,
            "median_tokens_per_second": statistics.median(rates), "runs": runs, "warmup": warmup}


def llama2c_bench(model: Path, prompt: str, tokens: int, runs: int, warmup: int) -> dict:
    binary = shutil.which("llama2-run") or str(PREFIX / "llama2.c/current/bin/llama2-run")
    if not Path(binary).is_file() or not LLAMA2_TOKENIZER.is_file():
        raise RuntimeError("llama2.c o su tokenizer no está instalado")
    command = [binary, str(model), "-z", str(LLAMA2_TOKENIZER), "-i", prompt,
               "-n", str(tokens), "-s", "1"]
    rates = []
    for index in range(warmup + runs):
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"llama2.c falló:\n{result.stderr[-1800:]}")
        match = re.search(r"achieved\s+tok/s:\s*([0-9.]+)", result.stdout + result.stderr)
        if not match:
            raise RuntimeError("llama2.c no reportó tok/s:\n" + (result.stdout + result.stderr)[-1200:])
        if index >= warmup:
            rates.append(float(match.group(1)))
    return {"engine": "llama2.c (modelo/formato propios; no comparable con GGUF)",
            "model": str(model), "tokens_per_second": rates,
            "median_tokens_per_second": statistics.median(rates), "runs": runs, "warmup": warmup}


def show(results: list[dict]) -> None:
    print("\nMediana de generación (tokens/s; mismo GGUF para llama.cpp y OpenVINO):")
    for result in results:
        print(f"  {result['engine']}: {result['median_tokens_per_second']:.2f} tok/s "
              f"(corridas: {', '.join(f'{rate:.2f}' for rate in result['tokens_per_second'])})")
    comparable = [result for result in results if result["engine"] in ("llama.cpp", "OpenVINO GenAI CPU")]
    if len(comparable) == 2:
        winner = max(comparable, key=lambda row: row["median_tokens_per_second"])
        other = min(comparable, key=lambda row: row["median_tokens_per_second"])
        ratio = winner["median_tokens_per_second"] / other["median_tokens_per_second"]
        print(f"\nMás rápido en esta máquina y con este modelo: {winner['engine']} ({ratio:.2f}×).")
    print("llama2.c se reporta aparte porque usa un checkpoint TinyStories distinto, no el GGUF comparado.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="GGUF compartido por llama.cpp y OpenVINO")
    parser.add_argument("--prompt", default=PROMPT_DEFAULT)
    parser.add_argument("--tokens", type=int, default=48, help="Tokens máximos por corrida")
    parser.add_argument("--runs", type=int, default=3, help="Corridas medidas por motor")
    parser.add_argument("--warmup", type=int, default=1, help="Corridas descartadas por motor")
    parser.add_argument("--llama2-model", type=Path, help="Checkpoint nativo opcional de llama2.c; resultado separado")
    parser.add_argument("--json", type=Path, help="Guarda mediciones JSON en esta ruta")
    args = parser.parse_args()
    if not args.model.is_file():
        parser.error(f"No existe el modelo GGUF: {args.model}")
    if args.tokens < 1 or args.runs < 1 or args.warmup < 0:
        parser.error("tokens y runs deben ser positivos; warmup no puede ser negativo")
    results = [llama_cpp_bench(args.model.resolve(), args.prompt, args.tokens, args.runs, args.warmup),
               openvino_bench(args.model.resolve(), args.prompt, args.tokens, args.runs, args.warmup)]
    if args.llama2_model:
        if not args.llama2_model.is_file():
            parser.error(f"No existe el checkpoint llama2.c: {args.llama2_model}")
        results.append(llama2c_bench(args.llama2_model.resolve(), args.prompt, args.tokens, args.runs, args.warmup))
    show(results)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(f"\nInforme JSON: {args.json}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error)) from error
