#!/usr/bin/env python3
"""List, recommend and download engine-compatible models from a small catalog."""

import argparse
import os
from pathlib import Path
import shutil
import sys
import tomllib
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PREFIX = Path(os.environ.get("INFERENCE_PREFIX", Path.home() / ".local/share/poc-inference")).expanduser().absolute()
MODELS = Path(os.environ.get("INFERENCE_MODELS_DIR", PREFIX / "models")).expanduser().absolute()
CATALOG = ROOT / "build/models/catalog.toml"


def catalog(engine: str) -> list[dict]:
    with CATALOG.open("rb") as stream:
        items = tomllib.load(stream).get("models", [])
    return [item for item in items if item["engine"] == engine]


def total_ram_gb() -> float:
    try:
        if sys.platform == "linux":
            with open("/proc/meminfo", encoding="utf-8") as stream:
                kb = next(int(line.split()[1]) for line in stream if line.startswith("MemTotal:"))
            return kb / 1024 / 1024
        if sys.platform == "darwin":
            import subprocess
            total = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True))
            return total / 1024**3 * 0.65
    except (OSError, StopIteration, ValueError):
        pass
    return 0


def model_path(item: dict) -> Path:
    return MODELS / item["engine"] / item["file"]


def show(engine: str, smart: bool = False) -> None:
    ram = total_ram_gb()
    choices = catalog(engine)
    if smart:
        print(f"RAM total estimada: {ram:.1f} GiB; clasificación por requisito mínimo:")
    if not choices:
        print("No hay modelos en el catálogo que cumplan el filtro de memoria.")
        return
    for item in choices:
        state = "descargado" if model_path(item).is_file() else "no descargado"
        tier = "Eficiente" if ram >= item["ram_gb"] * 2 else "Suficiente" if ram >= item["ram_gb"] else "Excede"
        marker = {"Eficiente": "✓", "Suficiente": "~", "Excede": "!"}[tier]
        print(f"{marker} {tier:10} {item['id']:22} {item['name']} | RAM ≥ {item['ram_gb']} GiB | ~{item['size_gb']} GiB | {state}")


def download(engine: str, model_id: str) -> None:
    item = next((entry for entry in catalog(engine) if entry["id"] == model_id), None)
    if not item:
        raise ValueError(f"Modelo {model_id!r} no existe para {engine}; consulta: just models {engine}")
    ram = total_ram_gb()
    if ram < item["ram_gb"]:
        print(f"Advertencia: {item['name']} estima {item['ram_gb']} GiB de RAM; este equipo tiene {ram:.1f} GiB.")
        if not sys.stdin.isatty() or input("¿Continuar de todas formas? [s/N] ").strip().lower() not in ("s", "si", "sí", "y", "yes"):
            print("Descarga cancelada.")
            return
    dest = model_path(item)
    if dest.exists():
        print(f"Ya descargado: {dest}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    temporary = dest.with_name(dest.name + ".part")
    request = urllib.request.Request(item["url"], headers={"User-Agent": "poc-inference/1"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, temporary.open("wb") as output:
            shutil.copyfileobj(response, output)
        if temporary.stat().st_size < 1024:
            raise ValueError("La descarga es demasiado pequeña; verifica el catálogo y el acceso al modelo")
        temporary.replace(dest)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    print(f"Descargado: {dest}")
    if engine == "llama2.c":
        tokenizer = PREFIX / "llama2.c/current/share/tokenizer.bin"
        print(f'Ejecuta con: llama2-run "{dest}" -z "{tokenizer}" -i "Once upon a time"')
    else:
        print("Ejecuta con: llama-cli -m " + str(dest) + ' -p "Hola"')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("list", "recommend", "download"))
    parser.add_argument("engine", choices=("llama.cpp", "llama2.c"))
    parser.add_argument("model_id", nargs="?")
    args = parser.parse_args()
    if args.action == "download":
        if not args.model_id:
            parser.error("download requiere un ID de modelo")
        download(args.engine, args.model_id)
    else:
        show(args.engine, smart=args.action == "recommend")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
