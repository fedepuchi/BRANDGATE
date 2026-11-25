"""Interfaz común de proveedor (docs/07-proveedores-api.md): la aduana no conoce a Gemini."""

from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel, Field


class ImageOut(BaseModel):
    mime: str
    data_b64: str
    alt: str = ""


class ProviderResult(BaseModel):
    text: str = ""
    images: list[ImageOut] = Field(default_factory=list)
    model: str = ""
    provider: str = ""
    demo: bool = False


class ProviderError(Exception):
    """Error del proveedor con un mensaje seguro (nunca incluye la clave)."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class Provider(Protocol):
    name: str

    def generate(self, prompt: str, *, want_image: bool = False, lang: str = "es") -> ProviderResult: ...
