"""IA local: modelo en el propio equipo (llama.cpp). Nada de lo que procesa sale por la red."""

from .local import LlamaLocalAI, LocalAI, LocalAIUnavailable, find_model

__all__ = ["LlamaLocalAI", "LocalAI", "LocalAIUnavailable", "find_model"]
