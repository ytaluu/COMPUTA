"""Modelos de domínio para sessões de flow, snapshots, interrupções e cálculos."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


def utc_now_iso() -> str:
    """Retorna timestamp ISO-8601 em UTC sem microssegundos."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class FlowQuadrant(str, Enum):
    """Quadrantes do modelo Desafio x Habilidade de Csikszentmihalyi."""

    FLOW = "flow"
    ANXIETY = "anxiety"
    BOREDOM = "boredom"
    APATHY = "apathy"


class InterruptionKind(str, Enum):
    """Causas recorrentes de quebra de flow na Engenharia Elétrica."""

    DATASHEET = "falta_datasheet"
    BENCH_HARDWARE = "bancada_hardware"
    SIMULATION_WAIT = "espera_simulacao"
    SCOPE_CHANGE = "alteracao_escopo"
    COMMUNICATION = "comunicacao"
    OTHER = "outro"


INTERRUPTION_LABELS: dict[str, str] = {
    InterruptionKind.DATASHEET.value: "Falta de datasheet / parâmetro",
    InterruptionKind.BENCH_HARDWARE.value: "Imprevisto físico / bancada",
    InterruptionKind.SIMULATION_WAIT.value: "Espera de simulação / síntese",
    InterruptionKind.SCOPE_CHANGE.value: "Dúvida de norma / mudança de escopo",
    InterruptionKind.COMMUNICATION.value: "Mensagem / reunião / ligação",
    InterruptionKind.OTHER.value: "Outro motivo",
}


@dataclass(frozen=True)
class ElectricalProfile:
    """Perfil de trabalho elétrico com parâmetros para induzir e proteger o flow."""

    key: str
    name: str
    description: str
    break_ratio: float
    eye_rest_threshold_min: int
    recommended_min_block_min: int
    preflight_checklist: tuple[str, ...]


@dataclass
class FlowSession:
    """Representa uma sessão de imersão (Flowmodoro) em Engenharia Elétrica."""

    id: int | None
    title: str
    profile_key: str
    started_at: str
    challenge: int
    skill: int
    clarity: int
    premises: str = ""
    ended_at: str | None = None
    focused_seconds: int = 0
    recommended_break_seconds: int = 0
    flow_rating: int | None = None
    quadrant: str = ""
    where_stopped: str = ""
    next_step: str = ""
    blocker: str = ""
    status: str = "active"


@dataclass
class ParkingItem:
    """Item capturado no Parking Lot para não quebrar o foco."""

    id: int | None
    session_id: int | None
    content: str
    category: str = "pendencia"
    resolved: bool = False
    created_at: str = field(default_factory=utc_now_iso)


@dataclass
class InterruptionEvent:
    """Registro de quebra de contexto durante uma sessão."""

    id: int | None
    session_id: int
    kind: str
    note: str = ""
    created_at: str = field(default_factory=utc_now_iso)


@dataclass
class BenchCalculationLog:
    """Cálculo elétrico ou medição executada in-flow e vinculada à sessão."""

    id: int | None
    session_id: int | None
    tool_name: str
    summary: str
    inputs: dict[str, Any]
    outputs: dict[str, Any]
    created_at: str = field(default_factory=utc_now_iso)
