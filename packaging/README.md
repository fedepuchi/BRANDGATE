# Cómo se construyen las apps de BrandGate

Adaptado de DATAPILOT ([ADR 0003](../docs/adr/0003-reutilizar-datapilot-por-copia.md)). En las dos, la app corre en un
Python completo incluido dentro, con las dependencias de [`requirements.txt`](requirements.txt). El modelo de la IA
local (4,7 GB) **no va dentro**: se reutiliza el de DATAPILOT o se descarga desde la app («Este equipo»).

## Mac (Apple Silicon)

En un Mac M1 o posterior, con `uv` instalado:

```bash
python3 packaging/build_macos.py
```

Sale `dist/BrandGate.app` y `dist/BrandGate-<versión>-macos-arm64.dmg`. El script corre el autodiagnóstico y no
publica si falla. La firma es *ad hoc*: en **otro** Mac, la primera vez hay que permitirla en Ajustes del Sistema >
Privacidad y seguridad. Para evitar ese aviso hacen falta una cuenta Apple Developer (`--sign-identity`) y notarizar.

## Windows

No se puede construir desde un Mac. Dos formas:

- **GitHub Actions** (`.github/workflows/build-windows.yml`): subir una rama `build/…` o una etiqueta `v…`, o «Run
  workflow». El instalador queda como artefacto `BrandGate-windows` (7 días). Gasta minutos del plan (Windows ×2).
- **En una PC con Windows**, con Python 3.11 e Inno Setup 6: `py -3.11 packaging\build_windows.py`.

Sale `dist\BrandGate-Setup-<versión>.exe` (instala por usuario, sin permisos de administrador). No está firmado:
SmartScreen puede avisar; si Windows bloquea el `.exe`, la carpeta instalada trae «Abrir sin lanzador.cmd».
En Actions no hay placa NVIDIA: la carga de llama.cpp con CUDA se comprueba en la PC con «Diagnóstico.cmd».

## Icono

`uv run --no-project --with pillow python packaging/make_icon.py` regenera `brandgate.png` y `brandgate.ico`. El logotipo es una M hecha con dos arcos (dos puertas, la segunda en ámbar); las otras opciones que se dibujaron están en `docs/assets/logo/`.
