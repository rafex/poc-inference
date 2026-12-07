#!/usr/bin/env python3
"""Check profile dependencies and expose active engine commands to the user."""

import argparse
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/build"))
from profile import load

PREFIX = Path(os.environ.get("INFERENCE_PREFIX", Path.home() / ".local/share/poc-inference")).expanduser().absolute()
BIN_DIR = Path(os.environ.get("INFERENCE_BIN_DIR", Path.home() / ".local/bin")).expanduser().absolute()
ENGINES = {"llama.cpp": ("llama-cli", "llama-server", "llama-bench"),
           "llama2.c": ("llama2-run", "llama2-runq")}
BASE_COMMANDS = {"llama.cpp": ("git", "cmake", "cc", "c++"),
                 "llama2.c": ("git", "cc")}


def profile_data(name: str) -> dict:
    if name == "generic":
        return {}
    templates = ROOT / "build/templates"
    path = (templates / name / "build.toml").resolve()
    if not path.is_relative_to(templates) or not path.is_file():
        raise ValueError(f"Perfil desconocido: {name}")
    return load(str(path))


def check_dependencies(data: dict) -> None:
    deps = data.get("dependencies", {})
    missing_commands = [cmd for cmd in deps.get("commands", []) if not shutil.which(cmd)]
    pkg_config = shutil.which("pkg-config")
    missing_pkg_config = [pkg for pkg in deps.get("pkg_config", [])
                          if not pkg_config or subprocess.run([pkg_config, "--exists", pkg]).returncode]
    if not missing_commands and not missing_pkg_config:
        print("Dependencias del perfil: disponibles")
        return
    print("Dependencias faltantes:")
    for item in missing_commands:
        print(f"  comando: {item}")
    for item in missing_pkg_config:
        print(f"  pkg-config: {item}")
    packages = deps.get("apt_packages", [])
    if packages:
        print("Paquetes sugeridos (Debian/Ubuntu): sudo apt-get install " + " ".join(packages))
    if platform.system() == "Darwin":
        print("En macOS, instala los equivalentes con Homebrew según el perfil.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=ENGINES)
    parser.add_argument("profile", nargs="?", default="generic")
    args = parser.parse_args()
    profile = profile_data(args.profile)
    profile.setdefault("dependencies", {})
    profile["dependencies"]["commands"] = list(dict.fromkeys(
        [*BASE_COMMANDS[args.engine], *profile["dependencies"].get("commands", [])]))
    check_dependencies(profile)
    active = PREFIX / args.engine / "current"
    if not active.is_dir():
        print(f"No hay una versión activa de {args.engine}; ejecuta just install {args.engine}.", file=sys.stderr)
        return 1
    source_bin = active / "bin"
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    linked = []
    for name in ENGINES[args.engine]:
        source = source_bin / name
        if not source.is_file():
            continue
        target = BIN_DIR / name
        if target.exists() or target.is_symlink():
            if not target.is_symlink():
                raise ValueError(f"No reemplazo un archivo existente: {target}")
            if target.resolve() != source.resolve() and not target.resolve().is_relative_to(PREFIX / args.engine):
                raise ValueError(f"El enlace existente apunta fuera de la instalación: {target} -> {target.resolve()}")
            target.unlink()
        target.symlink_to(source)
        linked.append(name)
    if not linked:
        print(f"No se encontraron ejecutables de {args.engine} en {source_bin}", file=sys.stderr)
        return 1
    print(f"Comandos enlazados en {BIN_DIR}: {', '.join(linked)}")
    if str(BIN_DIR) not in os.environ.get("PATH", "").split(os.pathsep):
        print(f"Agrega esto a tu PATH: export PATH=\"{BIN_DIR}:$PATH\"")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
