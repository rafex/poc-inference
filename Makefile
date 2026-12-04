ENGINE ?= llama.cpp
PROFILE ?= generic
REF ?= latest
export ENGINE PROFILE REF

.PHONY: compile
compile:
	python3 scripts/build/inference_unix.py compile "$$ENGINE" "$$PROFILE" "$$REF"

.PHONY: package
package:
	python3 scripts/build/inference_unix.py package "$$ENGINE" "$$PROFILE" "$$REF"
