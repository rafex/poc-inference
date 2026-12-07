set positional-arguments := true

default:
    @just --list

profiles:
    @find build/templates -name build.toml | sort

compile engine profile="generic" ref="latest":
    make compile ENGINE="$1" PROFILE="$2" REF="$3"

install engine profile="generic" ref="latest":
    python3 scripts/build/inference_unix.py install "$1" "$2" "$3"

versions engine:
    python3 scripts/build/inference_unix.py versions "$1"

switch engine version:
    python3 scripts/build/inference_unix.py switch "$1" "$2"

package engine profile="generic" ref="latest":
    make package ENGINE="$1" PROFILE="$2" REF="$3"

# Sube un archivo generado por just package a GitHub Packages
publish archive:
    python3 scripts/build/inference_unix.py publish "$1"

# Revisa dependencias del perfil y prepara comandos en ~/.local/bin
post-install engine profile="generic":
    python3 scripts/post_install.py "$1" "$2"

# Lista modelos y recomienda según la RAM disponible
models engine="llama.cpp":
    python3 scripts/models.py list "$1"

models-smart engine="llama.cpp":
    python3 scripts/models.py recommend "$1"

model-download engine id:
    python3 scripts/models.py download "$1" "$2"

# Instala OpenVINO GenAI en un entorno virtual aislado
openvino-install:
    python3 scripts/openvino_backend.py install

# Muestra dispositivos OpenVINO disponibles
openvino-devices:
    python3 scripts/openvino_backend.py devices

# Ejecuta un GGUF con OpenVINO GenAI sobre CPU
openvino-run model prompt *args:
    python3 scripts/openvino_backend.py run "{{model}}" --prompt "{{prompt}}" {{args}}

# Compara llama.cpp y OpenVINO sobre el mismo GGUF; llama2.c queda como métrica separada
benchmark model *args:
    python3 scripts/benchmark.py "{{model}}" {{args}}
