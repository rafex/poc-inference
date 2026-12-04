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
```

`just compile MOTOR PERFIL REF` compila sin activar una versión. `just install MOTOR PERFIL REF` compila y activa. El perfil predeterminado es `generic`. Elige un perfil específico solo en hardware compatible.

```sh
just install llama.cpp lenovo/20frs09m1g
just install llama2.c lenovo/20frs09m1g
just switch llama.cpp ID_DE_VERSION
```

`REF` acepta un tag, rama o commit disponible en upstream. Por defecto, llama.cpp usa la última release de GitHub y llama2.c usa el HEAD de su rama predeterminada. Cada instalación registra el commit, plataforma, perfil y configuración en `manifest.json`.

## Ejecutar inferencia

```sh
base="${INFERENCE_PREFIX:-$HOME/.local/share/poc-inference}"
"$base/llama.cpp/current/bin/llama-cli" -m modelo.gguf
"$base/llama2.c/current/bin/llama2-run" stories15M.bin -z "$base/llama2.c/current/share/tokenizer.bin"
```

`llama2-runq` requiere un checkpoint cuantizado en el formato de llama2.c. Los modelos se descargan y guardan por separado siguiendo las instrucciones del motor. [llama.cpp](https://github.com/ggml-org/llama.cpp) · [llama2.c](https://github.com/karpathy/llama2.c)

El prefijo predeterminado es `~/.local/share/poc-inference`. Define `INFERENCE_PREFIX=/opt/poc-inference` si tu usuario tiene permisos de escritura en ese directorio. Consulta los [detalles del gestor](docs/build/inference_unix.md).

## Binarios de GitHub Releases

El workflow **Binarios por hardware** ejecuta `just package`, que delega en
`make package`. Un tag `v*` publica ambos motores con sus archivos
`tar.gz` y `SHA256SUMS` cuando termina toda la matriz. Las ejecuciones
manuales y de pull requests dejan los paquetes en los artefactos del workflow.

Cada archivo identifica el motor, perfil, sistema y arquitectura. Descarga
el paquete que corresponda a tu equipo, verifica su suma y extrae el
archivo. Dentro encontrarás los ejecutables en `bin/`, el manifiesto y,
para llama2.c, el tokenizer en `share/`. Los paquetes Linux requieren
una distribución con bibliotecas compatibles con Ubuntu 24.04 y las
dependencias del perfil, como OpenBLAS o Vulkan. Los perfiles de Raspberry
Pi se compilan para sistemas de 64 bits.

```sh
just package llama2.c lenovo/20frs09m1g
```

Los paquetes locales quedan en `dist/`.
