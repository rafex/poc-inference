# models

Lista, recomienda y descarga modelos compatibles con cada motor a partir de un catálogo curado.

- **Ruta:** `scripts/models.py`
- **SO requerido:** Linux, macOS
- **Dependencias:** Python 3.11+, acceso HTTPS; `llama-cli` para GGUF y `llama2-run` para checkpoints TinyStories

## Índice

[Requisitos](#requisitos) · [Uso](#uso) · [Opciones](#opciones) · [Variables de entorno](#variables-de-entorno) · [Ejemplos](#ejemplos) · [Fallos conocidos](#fallos-conocidos) · [Changelog](#changelog)

## Requisitos

El catálogo está en `build/models/catalog.toml`. Los requisitos de RAM son estimaciones para inferencia con contexto corto; la clasificación compara la RAM total del equipo: eficiente si tiene al menos el doble, suficiente si alcanza el mínimo y excede si no alcanza. El tamaño descargado y el contexto elegido también afectan el consumo real. Si un modelo supera la RAM detectada, la descarga requiere confirmación interactiva.

llama.cpp acepta GGUF. llama2.c usa checkpoints TinyStories en su formato nativo `.bin`; los formatos no son intercambiables. La descarga no obtiene licencia ni acceso a modelos restringidos. El catálogo inicial contiene modelos públicos.

## Uso

```sh
just models llama.cpp
just models-smart llama.cpp
just model-download llama.cpp qwen2.5-0.5b-q4
just models llama2.c
just model-download llama2.c tiny-stories-15m
llama2-run "$HOME/.local/share/poc-inference/models/llama2.c/stories15M.bin" -z "$HOME/.local/share/poc-inference/llama2.c/current/share/tokenizer.bin" -i "Once upon a time"
```

## Opciones

| Opción | Alias | Descripción |
|---|---|---|
| `list` | — | Muestra modelos del motor y estado de descarga. |
| `recommend` | — | Clasifica por RAM como eficiente, suficiente o excede. |
| `download <id>` | — | Descarga el modelo indicado y muestra el comando para ejecutarlo. |
| `llama.cpp` | — | Selecciona modelos GGUF. |
| `llama2.c` | — | Selecciona checkpoints compatibles con llama2.c. |

## Variables de entorno

| Variable | Descripción |
|---|---|
| `INFERENCE_MODELS_DIR` | Carpeta de modelos; predeterminado: `${INFERENCE_PREFIX:-~/.local/share/poc-inference}/models`. |
| `INFERENCE_PREFIX` | Prefijo base predeterminado para binarios y modelos. |

## Ejemplos

```sh
just models-smart llama.cpp
just model-download llama.cpp qwen2.5-0.5b-q4
INFERENCE_MODELS_DIR="$HOME/models" just model-download llama2.c tiny-stories-15m
llama-cli -m "$HOME/.local/share/poc-inference/models/llama.cpp/qwen2.5-0.5b-instruct-q4_k_m.gguf" -p "Hola"
llama2-run "$HOME/.local/share/poc-inference/models/llama2.c/stories15M.bin" -z "$HOME/.local/share/poc-inference/llama2.c/current/share/tokenizer.bin" -i "Once upon a time"
```

## Fallos conocidos

### `Modelo ... no existe para ...`

**Causa:** El ID no está en el catálogo o pertenece al otro motor.

**Solución:** Lista los IDs con `just models MOTOR` y vuelve a ejecutar la descarga.

### Error HTTP al descargar

**Causa:** El archivo cambió de nombre, el repositorio requiere acceso o Hugging Face no está disponible.

**Solución:** Revisa `build/models/catalog.toml`, el acceso al repositorio y la conexión HTTPS.

## Changelog

### [Unreleased]

- **feat:** añade catálogo y recomendaciones de modelos para ambos motores.
