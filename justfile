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
