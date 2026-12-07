# benchmark

Compara rendimiento de inferencia con corridas repetibles y genera un informe por motor.

- **Ruta:** `scripts/benchmark.py`
- **SO requerido:** Linux
- **Dependencias:** Python 3, `llama-cli`, OpenVINO GenAI instalado, modelo GGUF compatible

## Índice

[Requisitos](#requisitos) · [Uso](#uso) · [Opciones](#opciones) · [Variables de entorno](#variables-de-entorno) · [Ejemplos](#ejemplos) · [Fallos conocidos](#fallos-conocidos) · [Changelog](#changelog)

## Requisitos

Compara `llama.cpp` y OpenVINO sobre el mismo GGUF, prompt y límite de tokens. Descarta corridas de calentamiento, hace varias corridas medidas y ordena por la mediana de tokens por segundo. El resultado solo describe esta máquina, build, modelo, parámetros y estado térmico.

`llama2.c` acepta checkpoints nativos distintos. Puede incluirse con `--llama2-model` como referencia independiente; no participa en la selección del ganador porque el modelo y formato difieren.

## Uso

```sh
just benchmark modelo.gguf --tokens 48 --runs 3 --warmup 1
```

## Opciones

| Opción | Alias | Descripción |
|---|---|---|
| `<modelo.gguf>` | — | GGUF compartido por llama.cpp y OpenVINO. |
| `--prompt <texto>` | — | Prompt de prueba; valor predeterminado: `Di hola en una frase corta.` |
| `--tokens <n>` | — | Máximo de tokens por corrida; predeterminado: `48`. |
| `--runs <n>` | — | Corridas medidas por motor; predeterminado: `3`. |
| `--warmup <n>` | — | Corridas descartadas por motor; predeterminado: `1`. |
| `--llama2-model <archivo>` | — | Incluye llama2.c como medición separada. |
| `--json <ruta>` | — | Guarda mediciones detalladas en JSON. |

## Variables de entorno

| Variable | Descripción |
|---|---|
| `INFERENCE_PREFIX` | Prefijo con binarios, entorno OpenVINO y tokenizer llama2.c. |

## Ejemplos

```sh
just benchmark "$HOME/.local/share/poc-inference/models/llama.cpp/qwen2.5-0.5b-instruct-q4_k_m.gguf"
just benchmark modelo.gguf --tokens 64 --runs 5 --warmup 2 --json /tmp/benchmark.json
just benchmark modelo.gguf --llama2-model "$HOME/.local/share/poc-inference/models/llama2.c/stories15M.bin"
```

## Fallos conocidos

### `No encuentro llama-cli`

**Causa:** llama.cpp no está instalado o su versión activa no está enlazada.

**Solución:** Instala llama.cpp y ejecuta `just post-install llama.cpp`.

### `OpenVINO no está instalado`

**Causa:** Falta el entorno virtual del prefijo actual.

**Solución:** Ejecuta `just openvino-install`.

## Changelog

### [Unreleased]

- **feat:** compara llama.cpp y OpenVINO en el mismo GGUF e informa llama2.c por separado.
