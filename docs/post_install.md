# post_install

Comprueba dependencias declaradas por el perfil y crea enlaces de usuario para los binarios de la versión activa.

- **Ruta:** `scripts/post_install.py`
- **SO requerido:** Linux, macOS
- **Dependencias:** Python 3.11+, perfil de hardware opcional

## Índice

[Requisitos](#requisitos) · [Uso](#uso) · [Opciones](#opciones) · [Variables de entorno](#variables-de-entorno) · [Ejemplos](#ejemplos) · [Protecciones de seguridad](#protecciones-de-seguridad) · [Fallos conocidos](#fallos-conocidos) · [Changelog](#changelog)

## Requisitos

Debe existir una versión activa. Comprueba herramientas base del motor y dependencias `pkg-config`/paquetes del perfil. En caso de faltantes informa los paquetes sugeridos; no ejecuta `sudo` ni instala software del sistema.

## Uso

`just post-install MOTOR [PERFIL]`

## Opciones

| Opción | Alias | Descripción |
|---|---|---|
| `llama.cpp` | — | Enlaza `llama-cli`, `llama-server` y `llama-bench` disponibles. |
| `llama2.c` | — | Enlaza `llama2-run` y `llama2-runq`. |
| `PERFIL` | — | Perfil en `build/templates`; predeterminado: `generic`. |

## Variables de entorno

| Variable | Descripción |
|---|---|
| `INFERENCE_PREFIX` | Raíz de las instalaciones versionadas. |
| `INFERENCE_BIN_DIR` | Destino de enlaces; predeterminado: `~/.local/bin`. |

## Ejemplos

```sh
just post-install llama.cpp
just post-install llama.cpp lenovo/20frs09m1g
INFERENCE_BIN_DIR="$HOME/bin" just post-install llama2.c
```

## Protecciones de seguridad

No usa privilegios elevados. Si el destino de un enlace ya existe como archivo regular, aborta sin sobrescribirlo. Los enlaces creados apuntan a `current` para seguir el cambio de versión activa.

## Fallos conocidos

### `No hay una versión activa`

**Causa:** El motor no tiene enlace `current`.

**Solución:** Ejecuta `just install MOTOR PERFIL` antes de la post-instalación.

## Changelog

### [Unreleased]

- **feat:** verifica dependencias y crea enlaces de usuario.
