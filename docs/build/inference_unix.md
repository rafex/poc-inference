# inference_unix

Compila y gestiona versiones instaladas de llama.cpp y llama2.c.

- **Ruta:** `scripts/build/inference_unix.py`
- **SO requerido:** macOS, Linux
- **Dependencias:** Python 3.11+, Git, compilador C y, para llama.cpp, CMake y compilador C++.

## Índice

[Requisitos](#requisitos) · [Uso](#uso) · [Opciones](#opciones) · [Variables de entorno](#variables-de-entorno) · [Ejemplos](#ejemplos) · [Fallos conocidos](#fallos-conocidos) · [Changelog](#changelog)

## Requisitos

Usa un perfil de hardware compatible e instala las dependencias que declara.

## Uso

`python3 scripts/build/inference_unix.py ACCIÓN MOTOR [PERFIL_O_VERSIÓN] [REF]`

## Opciones

| Opción | Alias | Descripción |
|---|---|---|
| `compile` | — | Compila y guarda los artefactos locales. |
| `install` | — | Compila, instala y activa la versión. |
| `versions` | — | Lista las versiones instaladas. |
| `switch` | — | Activa el identificador de versión indicado. |

## Variables de entorno

| Variable | Descripción |
|---|---|
| `INFERENCE_PREFIX` | Reemplaza el prefijo de instalación predeterminado. |
| `CC` | Selecciona el compilador C para llama2.c. |

Los argumentos eligen el motor, el perfil y la referencia. Las variables controlan el entorno de compilación e instalación.

## Ejemplos

```sh
just install llama.cpp apple/silicon
INFERENCE_PREFIX="$HOME/inference" just install llama2.c
```

## Fallos conocidos

### `Perfil desconocido`

**Causa:** El perfil no existe en `build/templates`.

**Solución:** Consulta `just profiles` o usa `generic`.

## Changelog

### [Unreleased]

- **feat:** compila y gestiona versiones de ambos motores.
