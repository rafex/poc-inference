#!/usr/bin/env python3
"""Compile and manage versioned installations of local inference engines."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request

from profile import load

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".work"
PREFIX = Path(os.environ.get("INFERENCE_PREFIX", Path.home() / ".local/share/poc-inference")).absolute()
REPOS = {"llama.cpp": "ggml-org/llama.cpp", "llama2.c": "karpathy/llama2.c"}


def run(*args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def resolve(engine, ref):
    if ref == "latest" and engine == "llama.cpp":
        url = f"https://api.github.com/repos/{REPOS[engine]}/releases/latest"
        with urllib.request.urlopen(url, timeout=30) as response:
            ref = json.load(response)["tag_name"]
    return "HEAD" if ref == "latest" else ref


def configuration(name):
    if name == "generic":
        return {}
    directory = ROOT / "build/templates"
    path = (directory / name / "build.toml").resolve()
    if not path.is_relative_to(directory) or not path.is_file():
        raise ValueError(f"Perfil desconocido: {name}")
    data = load(str(path))
    expected_os = data.get("hardware", {}).get("os")
    if expected_os and expected_os != platform.system().lower():
        raise ValueError(f"El perfil {name} requiere {expected_os}")
    return data


def build(engine, name, requested_ref):
    options = configuration(name)
    ref = resolve(engine, requested_ref)
    if ref.startswith("-"):
        raise ValueError("Referencia Git inválida")
    source = WORK / "sources" / engine
    source.parent.mkdir(parents=True, exist_ok=True)
    if not (source / "HEAD").exists():
        subprocess.run(["git", "init", "--bare", str(source)], check=True)
    url = f"https://github.com/{REPOS[engine]}.git"
    subprocess.run(["git", "-C", str(source), "fetch", "--depth=1", url, ref], check=True)
    revision = run("git", "-C", str(source), "rev-parse", "FETCH_HEAD")
    compiler = shlex.split(os.environ.get("CC") or "cc")
    if not compiler:
        raise ValueError("CC vacío")
    manifest = {
        "engine": engine, "commit": revision, "profile": name,
        "platform": platform.system().lower(), "arch": platform.machine(),
        "compiler": run(*compiler, "--version"),
        "configuration": options,
        "package_layout": 1,
    }
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()[:12]
    version = f"{revision[:12]}-{platform.system().lower()}-{platform.machine()}-{digest}"
    artifacts = WORK / "artifacts" / engine
    artifacts.mkdir(parents=True, exist_ok=True)
    destination = artifacts / version
    if destination.is_dir():
        return destination

    with tempfile.TemporaryDirectory(dir=artifacts) as temporary:
        temp = Path(temporary)
        checkout = temp / "source"
        checkout.mkdir()
        with subprocess.Popen(["git", "-C", str(source), "archive", revision], stdout=subprocess.PIPE) as archive:
            subprocess.run(["tar", "-xf", "-", "-C", str(checkout)], stdin=archive.stdout, check=True)
            if archive.wait():
                raise RuntimeError("No se pudo extraer la revisión upstream")
        stage = temp / "stage"
        build_options = options.get("build", {})
        if engine == "llama.cpp":
            flags = dict(options.get("cmake", {}).get("flags", {}))
            flags.setdefault("GGML_NATIVE", "OFF")
            flags.setdefault("LLAMA_BUILD_TESTS", "OFF")
            flags.setdefault("LLAMA_BUILD_EXAMPLES", "OFF")
            flags.setdefault("BUILD_SHARED_LIBS", "OFF")
            cpu = options.get("compiler", {})
            cpu_flags = [f"-{key}={cpu[key]}" for key in ("march", "mcpu", "mtune") if cpu.get(key)]
            if cpu_flags:
                flags.setdefault("CMAKE_C_FLAGS", " ".join(cpu_flags))
                flags.setdefault("CMAKE_CXX_FLAGS", " ".join(cpu_flags))
            output = temp / "cmake"
            command = ["cmake", "-S", str(checkout), "-B", str(output),
                       "-DCMAKE_BUILD_TYPE=Release",
                       *[f"-D{key}={value}" for key, value in flags.items()]]
            generator = build_options.get("generator", options.get("cmake", {}).get("generator"))
            if generator:
                command.extend(["-G", generator])
            subprocess.run(command, check=True)
            subprocess.run(["cmake", "--build", str(output), "--config", "Release",
                            "--parallel", str(build_options.get("jobs", min(os.cpu_count() or 1, 4)))], check=True)
            subprocess.run(["cmake", "--install", str(output), "--config", "Release",
                            "--prefix", str(stage)], check=True)
        else:
            bin_dir = stage / "bin"
            bin_dir.mkdir(parents=True)
            tokenizer = stage / "share/tokenizer.bin"
            tokenizer.parent.mkdir()
            shutil.copy2(checkout / "tokenizer.bin", tokenizer)
            cpu = options.get("compiler", {})
            flags = ["-O3", *[f"-{key}={cpu[key]}" for key in ("march", "mcpu", "mtune") if cpu.get(key)],
                     *options.get("llama2c", {}).get("cflags", [])]
            for source_name, binary in (("run", "llama2-run"), ("runq", "llama2-runq")):
                subprocess.run([*compiler, *flags, str(checkout / f"{source_name}.c"),
                                "-o", str(bin_dir / binary), "-lm"], check=True)
        shutil.copy2(checkout / "LICENSE", stage / "LICENSE.upstream")
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        stage.rename(destination)
    return destination


def activate(base, version):
    if Path(version).name != version or version in {".", ".."}:
        raise ValueError("Identificador de versión inválido")
    if not (base / "versions" / version / "manifest.json").is_file():
        raise ValueError(f"Versión sin instalar: {version}")
    with tempfile.TemporaryDirectory(dir=base) as temporary:
        link = Path(temporary) / "current"
        link.symlink_to(Path("versions") / version)
        link.replace(base / "current")


def publish(path):
    path = Path(path).resolve()
    if not path.is_file() or not path.name.endswith(".tar.gz"):
        raise ValueError("Indica el archivo .tar.gz generado por just package")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    repository = "ghcr.io/rafex/poc-inference"
    reference = f"{repository}:sha256-{digest}"
    subprocess.run([
        "oras", "push", reference,
        "--artifact-type", "application/vnd.rafex.inference.package.v1",
        "--annotation", "org.opencontainers.image.source=https://github.com/rafex/poc-inference",
        "--annotation", f"org.opencontainers.image.title={path.name}",
        f"{path.name}:application/gzip",
    ], cwd=path.parent, check=True)
    print(reference)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("compile", "package", "install", "versions", "switch"))
    parser.add_argument("engine", metavar="MOTOR_O_ARCHIVO")
    parser.add_argument("profile_or_version", nargs="?", default="generic")
    parser.add_argument("ref", nargs="?", default="latest")
    args = parser.parse_args()
    if args.action == "publish":
        publish(args.engine)
        return
    if args.engine not in REPOS:
        parser.error("Motor inválido. Usa llama.cpp o llama2.c")
    base = PREFIX / args.engine
    versions = base / "versions"
    if args.action == "versions":
        current = base / "current"
        for path in sorted(versions.glob("*/manifest.json")):
            active = " (activa)" if path.parent == current.resolve() else ""
            print(path.parent.name + active)
    elif args.action == "switch":
        activate(base, args.profile_or_version)
    else:
        artifact = build(args.engine, args.profile_or_version, args.ref)
        if args.action == "compile":
            print(artifact)
            return
        if args.action == "package":
            output = ROOT / "dist"
            output.mkdir(exist_ok=True)
            profile = args.profile_or_version.replace("/", "-")
            path = output / f"{args.engine}-{profile}-{artifact.name}.tar.gz"
            with tarfile.open(path, "w:gz") as archive:
                archive.add(artifact, arcname=path.name.removesuffix(".tar.gz"))
            print(path)
            return
        versions.mkdir(parents=True, exist_ok=True)
        destination = versions / artifact.name
        if not destination.exists():
            with tempfile.TemporaryDirectory(dir=base) as temporary:
                staged = Path(temporary) / "version"
                shutil.copytree(artifact, staged, symlinks=True)
                staged.rename(destination)
        activate(base, artifact.name)
        print(base / "current/bin")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
