"""Catálogo de modelos del proxy: los del proveedor «antigravity» de Atlas, con su configuración."""
from typing import Optional

# Modelos por id. `proxy_server.MODELOS_INFO` sale de aquí.
MODEL_REGISTRY = {}


def _compute_default_max_output(context_window: int) -> int:
    """Máximo de tokens de salida por defecto, según la ventana de contexto."""
    if context_window >= 512_000:
        return 65536
    elif context_window >= 256_000:
        return 32768
    elif context_window >= 128_000:
        return 16384
    elif context_window >= 64_000:
        return 8192
    elif context_window >= 32_000:
        return 4096
    elif context_window >= 8_000:
        return 2048
    return 1024


class ModelConfig:
    """Configuración de un modelo: ventanas, capacidades y proveedor. Se registra al crearse."""

    def __init__(
        self,
        id: str,
        family: str,
        has_reasoning: bool = False,
        default_effort: str = "high",
        context_window: int = 4096,
        max_output_tokens: Optional[int] = None,
        supports_system: bool = True,
        supports_json_object: bool = True,
        input_limit: Optional[int] = None,
        provider: str = "antigravity",
        supports_chat: bool = True,
        al_vuelo: bool = False,
    ):
        self.id = id
        self.family = family
        self.has_reasoning = has_reasoning
        self.default_effort = default_effort
        self.context_window = context_window
        self.supports_system = supports_system
        self.supports_json_object = supports_json_object
        self.input_limit = input_limit
        self.supports_chat = supports_chat
        self.provider = provider
        # True si se armó para un id fuera del catálogo; el proxy no lo lista.
        self.al_vuelo = al_vuelo
        if max_output_tokens is not None:
            self.max_output_tokens = max_output_tokens
        else:
            self.max_output_tokens = _compute_default_max_output(self.context_window)
        if id:
            MODEL_REGISTRY[id] = self


# Los nombres retirados por Google siguen aquí: el cliente los sirve con su sucesor
# (`client.resolver_nombre_backend`).
ModelConfig(
    id='gemini-3.1-flash-lite',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=8192,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.5-flash-lite',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_535,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.6-flash',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='medium',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-2.5-pro',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=32_768,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.8-flash',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.8-flash-high',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.8-flash-medium',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='medium',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.8-flash-low',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.8-flash-tiered',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-4-hydrogen-high',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-4-hydrogen-medium',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='medium',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-4-hydrogen-low',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-4-hydrogen-xhigh',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.7-flash',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='medium',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.7-flash-high',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.7-flash-medium',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='medium',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.7-flash-low',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.6-flash-high',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.6-flash-medium',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='medium',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.6-flash-low',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.1-pro',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.1-pro-low',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.1-pro-high',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='claude-sonnet-4-6',
    family='claude',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=250_000,
    max_output_tokens=64_000,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='claude-opus-4-6-thinking',
    family='claude',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=250_000,
    max_output_tokens=64_000,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gpt-oss-120b-medium',
    family='gpt-oss',
    provider='antigravity',
    has_reasoning=True,
    default_effort='medium',
    context_window=131_072,
    max_output_tokens=32_768,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-pro-agent',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3-flash-agent',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3-flash',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='high',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.1-flash-image',
    family='gemini',
    provider='antigravity',
    has_reasoning=False,
    default_effort='none',
    context_window=65_536,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=False,
)

ModelConfig(
    id='gemini-3.5-flash-low',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-3.5-flash-extra-low',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=65_536,
    supports_system=True,
    supports_json_object=True,
)

ModelConfig(
    id='gemini-2.5-flash',
    family='gemini',
    provider='antigravity',
    has_reasoning=True,
    default_effort='low',
    context_window=1_048_576,
    max_output_tokens=8192,
    supports_system=True,
    supports_json_object=True,
)
