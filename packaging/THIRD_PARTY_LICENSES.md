# Licencias de terceros

BrandGate es de **todos los derechos reservados** (ver `LICENSE` del proyecto). Las apps instaladas incluyen software
libre de terceros. Esta tabla es un resumen; la licencia de cada paquete de Python está en su carpeta `*.dist-info`
dentro de `site-packages`. Es un inventario técnico, **no asesoramiento legal**: conviene que un abogado lo revise
antes de distribuir comercialmente.

| Componente | Licencia | Notas |
|---|---|---|
| Python (python-build-standalone en macOS; paquete embebido de python.org en Windows) | PSF License | La versión de macOS incluye OpenSSL (Apache-2.0), SQLite (dominio público) y otros |
| llama.cpp y llama-cpp-python (motor de la IA local) | MIT | En Mac usa Metal; en Windows, CUDA |
| **Qwen2.5-7B-Instruct** (modelo de la IA local) | Apache-2.0 | **No va en el instalador**: se reutiliza el de DataPilot o se descarga si la persona lo pide |
| FastAPI, pydantic, httpx, keyring, anyio, h11, annotated-types, pythonnet, clr-loader | MIT / BSD | `pythonnet` solo en Windows |
| Starlette, uvicorn, pywebview, click, idna, Jinja2, MarkupSafe, NumPy, bottle | BSD / MIT | |
| pyobjc (solo macOS) | MIT | Lo usa pywebview |
| diskcache | Apache-2.0 | La usa llama-cpp-python |
| typing-extensions | PSF License | |
| certifi | MPL-2.0 | Copyleft por archivo; no se modifica |
| PyInstaller (solo para construir `BrandGate.exe` en Windows) | GPL-2.0-or-later con excepción | La excepción permite usar el lanzador en programas con cualquier licencia |
| Inno Setup (solo para construir el instalador de Windows) | Licencia propia, gratuita | |

## No es código abierto (se usa, no se modifica)

Las bibliotecas de CUDA de NVIDIA (`nvidia-cuda-runtime-cu12`, `nvidia-cublas-cu12`; **solo Windows**) tienen licencia
propietaria de NVIDIA, que permite redistribuirlas junto a una aplicación bajo sus condiciones.
