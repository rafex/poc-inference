# poc-inference

Compila e instala llama.cpp y llama2.c para inferencia local. Cada motor conserva sus propias versiones y su propio enlace `current`.

## Requisitos

Linux o macOS con Git, Python 3.11+, un compilador C/C++, GNU Make y Just. llama.cpp también requiere CMake y las bibliotecas del perfil elegido.

## Instalación

```sh
just profiles
just install llama.cpp
just install llama2.c
just versions llama.cpp
just versions llama2.c
just post-install llama.cpp
just models-smart llama.cpp
just openvino-install
just openvino-devices
just benchmark "$HOME/.local/share/poc-inference/models/llama.cpp/qwen2.5-0.5b-instruct-q4_k_m.gguf"
```

`just compile MOTOR PERFIL REF` compila sin activar una versión. `just install MOTOR PERFIL REF` compila y activa. El perfil predeterminado es `generic`. Elige un perfil específico solo en hardware compatible.

```sh
just install llama.cpp lenovo/20frs09m1g
just install llama2.c lenovo/20frs09m1g
just switch llama.cpp ID_DE_VERSION
```

`REF` acepta un tag, rama o commit disponible en upstream. Por defecto, llama.cpp usa la última release de GitHub y llama2.c usa el HEAD de su rama predeterminada. Cada instalación registra el commit, plataforma, perfil y configuración en `manifest.json`.

`just post-install MOTOR PERFIL` revisa las dependencias declaradas por el perfil y crea enlaces de usuario en `~/.local/bin` para la versión activa. No instala paquetes del sistema: muestra los comandos faltantes y los paquetes sugeridos. `just models-smart MOTOR` clasifica el catálogo según RAM total; `just model-download MOTOR ID` descarga un modelo y pide confirmación si su requisito estimado supera la RAM del equipo. Los modelos se guardan fuera de los binarios en `INFERENCE_MODELS_DIR` o `~/.local/share/poc-inference/models`. Consulta [post-instalación](docs/post_install.md) y [gestión de modelos](docs/models.md).

Para comparar el mismo archivo GGUF mediante OpenVINO GenAI en CPU, ejecuta `just openvino-install` y luego `just openvino-run RUTA_AL_GGUF "prompt"`. OpenVINO queda en un entorno virtual separado bajo el prefijo de `poc-inference`.

`just benchmark MODELO.gguf` repite mediciones de `llama.cpp` y OpenVINO con el mismo prompt/modelo, descarta una corrida de calentamiento y compara la mediana de tokens por segundo. Puede añadir `--llama2-model stories15M.bin` para incluir `llama2.c` como referencia separada; ese valor no se enfrenta a los otros motores porque usa otro modelo y formato.

## Ejecutar inferencia

```sh
base="${INFERENCE_PREFIX:-$HOME/.local/share/poc-inference}"
"$base/llama.cpp/current/bin/llama-cli" -m modelo.gguf
"$base/llama2.c/current/bin/llama2-run" stories15M.bin -z "$base/llama2.c/current/share/tokenizer.bin"
```

`llama2-runq` requiere un checkpoint cuantizado en el formato de llama2.c. Los modelos se descargan y guardan por separado mediante el catálogo. llama.cpp usa GGUF; llama2.c usa checkpoints nativos TinyStories `.bin`, no intercambiables. [llama.cpp](https://github.com/ggml-org/llama.cpp) · [llama2.c](https://github.com/karpathy/llama2.c)

El prefijo predeterminado es `~/.local/share/poc-inference`. Define `INFERENCE_PREFIX=/opt/poc-inference` si tu usuario tiene permisos de escritura en ese directorio. Consulta los [detalles del gestor](docs/build/inference_unix.md).

## Paquetes compilados en cada máquina

Ejecuta el build en la máquina física con su perfil. `just package` delega
en `make package` y guarda el archivo en `dist/`. El paquete incluye los
binarios y el manifiesto con la revisión upstream y el perfil.

```sh
just package llama.cpp lenovo/20frs09m1g
just package llama2.c lenovo/20frs09m1g
```

Para publicar, instala ORAS e inicia sesión en GHCR con un token clásico de
GitHub que tenga `write:packages`. ORAS solicita el token de forma interactiva.

```sh
oras login ghcr.io -u rafex
just publish dist/NOMBRE_DEL_ARCHIVO.tar.gz
```

El comando imprime la referencia OCI para descargar ese archivo con
`oras pull REFERENCIA`. La etiqueta contiene el SHA-256 del archivo. El
nombre del archivo identifica el motor, perfil, sistema y arquitectura.
Usa el paquete en equipos compatibles con el perfil y las bibliotecas
del sistema donde se compiló. GHCR crea los paquetes nuevos como privados
por defecto.
