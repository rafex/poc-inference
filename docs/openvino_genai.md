# openvino_genai

Instala OpenVINO GenAI en un entorno virtual aislado y ejecuta modelos GGUF en CPU para comparar inferencia en hardware Intel.

- **Ruta:** `scripts/openvino_backend.py`
- **SO requerido:** Linux
- **Dependencias:** Python 3, acceso HTTPS y un modelo GGUF compatible

## Índice

[Requisitos](#requisitos) · [Uso](#uso) · [Opciones](#opciones) · [Variables de entorno](#variables-de-entorno) · [Ejemplos](#ejemplos) · [Fallos conocidos](#fallos-conocidos) · [Changelog](#changelog)

## Requisitos

El comando instala `openvino-genai` de PyPI en `INFERENCE_PREFIX/openvino/venv`, sin modificar el Python del sistema. La primera instalación necesita internet. La prueba inicial usa CPU y GGUF existente; no requiere volver a descargar el modelo.

## Uso

```sh
just openvino-install
just openvino-devices
just openvino-run "$HOME/.local/share/poc-inference/models/llama.cpp/qwen2.5-0.5b-instruct-q4_k_m.gguf" "Di hola en una frase corta." --max-new-tokens 24
```

## Opciones

| Opción | Alias | Descripción |
|---|---|---|
| `install` | — | Crea el entorno virtual e instala OpenVINO GenAI. |
| `devices` | — | Lista los dispositivos visibles para OpenVINO. |
| `run <modelo>` | — | Ejecuta un archivo GGUF. |
| `--prompt <texto>` | — | Texto de entrada obligatorio. |
| `--device CPU\|GPU\|AUTO` | — | Dispositivo OpenVINO; predeterminado: `CPU`. |
| `--max-new-tokens <n>` | — | Límite de tokens de salida; predeterminado: `64`. |

## Variables de entorno

| Variable | Descripción |
|---|---|
| `INFERENCE_PREFIX` | Prefijo de instalación; OpenVINO se guarda dentro de `openvino/venv`. |

## Ejemplos

```sh
just openvino-install
just openvino-devices
just openvino-run "$HOME/.local/share/poc-inference/models/llama.cpp/qwen2.5-0.5b-instruct-q4_k_m.gguf" "Hola" --device CPU --max-new-tokens 24
INFERENCE_PREFIX="$HOME/ai" just openvino-install
```

## Fallos conocidos

### `OpenVINO no está instalado`

**Causa:** No existe el entorno virtual de OpenVINO para el prefijo actual.

**Solución:** Ejecuta `just openvino-install` con el mismo `INFERENCE_PREFIX`.

### Error al cargar el GGUF

**Causa:** La versión instalada no reconoce la arquitectura GGUF o el archivo no es compatible con el frontend GGUF de GenAI.

**Solución:** Prueba un GGUF compatible actualizado o exporta el checkpoint a OpenVINO IR con las herramientas oficiales.

## Changelog

### [Unreleased]

- **feat:** añade backend experimental OpenVINO GenAI para probar GGUF en CPU.
