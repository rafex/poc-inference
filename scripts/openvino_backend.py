#!/usr/bin/env python3
"""Install and run OpenVINO GenAI in an isolated user virtual environment."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import venv

PREFIX = Path(os.environ.get("INFERENCE_PREFIX", Path.home() / ".local/share/poc-inference")).expanduser().absolute()
VENV = PREFIX / "openvino" / "venv"
PYTHON = VENV / "bin/python"


def install() -> None:
    VENV.parent.mkdir(parents=True, exist_ok=True)
    if not PYTHON.is_file():
        venv.EnvBuilder(with_pip=True).create(VENV)
    subprocess.run([str(PYTHON), "-m", "pip", "install", "--upgrade", "openvino-genai"], check=True)
    subprocess.run([str(PYTHON), "-c", "import openvino_genai, openvino; print('OpenVINO GenAI', openvino_genai.__version__ if hasattr(openvino_genai, '__version__') else 'ready', '| OpenVINO', openvino.__version__)"], check=True)
    print(f"Entorno listo: {VENV}")


def worker(model: str, prompt: str, device: str, max_new_tokens: int) -> None:
    import openvino_genai as ov_genai

    pipeline = ov_genai.LLMPipeline(model, device, GGUF_READER="FRONTEND")
    print(pipeline.generate(prompt, max_new_tokens=max_new_tokens))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("install", help="Crea el entorno virtual e instala OpenVINO GenAI")
    sub.add_parser("devices", help="Muestra dispositivos visibles para OpenVINO")
    run_parser = sub.add_parser("run", help="Ejecuta un modelo GGUF")
    run_parser.add_argument("model", type=Path)
    run_parser.add_argument("--prompt", required=True)
    run_parser.add_argument("--device", default="CPU", choices=("CPU", "GPU", "AUTO"))
    run_parser.add_argument("--max-new-tokens", type=int, default=64)
    args = parser.parse_args()

    if args.action == "install":
        install()
        return
    if not PYTHON.is_file():
        raise SystemExit("OpenVINO no está instalado. Ejecuta: just openvino-install")
    if args.action == "devices":
        subprocess.run([str(PYTHON), "-c", "from openvino import Core; print('Dispositivos:', ', '.join(Core().available_devices))"], check=True)
    elif args.action == "run":
        if not args.model.is_file():
            raise SystemExit(f"No existe el modelo: {args.model}")
        if args.max_new_tokens < 1:
            raise SystemExit("--max-new-tokens debe ser mayor que cero")
        command = [str(PYTHON), str(Path(__file__).resolve()), "_worker", str(args.model.resolve()),
                   args.prompt, args.device, str(args.max_new_tokens)]
        subprocess.run(command, check=True)
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "_worker":
        worker(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
    else:
        main()
