"""Motor de Flow: Flowmodoro adaptativo, modelo Desafio x Habilidade e diagnóstico de entrada."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from voltflow.core.models import FlowQuadrant
from voltflow.core.profiles import get_profile


@dataclass(frozen=True)
class EntryGuidance:
    """Recomendação gerada antes de iniciar uma sessão com base em clareza, desafio e habilidade."""

    quadrant: FlowQuadrant
    should_scope_first: bool
    recommended_warmup_min: int
    message: str


def validate_scale(value: int, field_name: str) -> int:
    """Valida escala subjetiva de 1 a 5."""
    if not 1 <= value <= 5:
        raise ValueError(f"'{field_name}' deve estar entre 1 e 5 (recebido: {value}).")
    return value


def classify_quadrant(challenge: int, skill: int) -> FlowQuadrant:
    """Classifica a sessão no modelo Desafio x Habilidade de Csikszentmihalyi."""
    validate_scale(challenge, "challenge")
    validate_scale(skill, "skill")

    if challenge <= 2 and skill <= 2:
        return FlowQuadrant.APATHY
    if challenge >= 3 and skill >= 3 and abs(challenge - skill) <= 1:
        return FlowQuadrant.FLOW
    if challenge > skill:
        return FlowQuadrant.ANXIETY
    return FlowQuadrant.BOREDOM


def evaluate_entry(challenge: int, skill: int, clarity: int, profile_key: str) -> EntryGuidance:
    """Avalia condições iniciais de flow e orienta o engenheiro antes da imersão."""
    validate_scale(clarity, "clarity")
    quadrant = classify_quadrant(challenge, skill)
    profile = get_profile(profile_key)

    if clarity <= 2:
        return EntryGuidance(
            quadrant=quadrant,
            should_scope_first=True,
            recommended_warmup_min=10,
            message=(
                "Clareza baixa: antes de abrir CAD/simulador, faça 10 min de levantamento "
                "(datasheets, tensão/corrente nominais e critério de pronto)."
            ),
        )

    if quadrant == FlowQuadrant.ANXIETY:
        return EntryGuidance(
            quadrant=quadrant,
            should_scope_first=True,
            recommended_warmup_min=15,
            message=(
                "Desafio acima do domínio atual: divida o circuito ou cálculo em um sub-bloco "
                "verificável de 15 min para reduzir carga cognitiva."
            ),
        )

    if quadrant == FlowQuadrant.BOREDOM:
        return EntryGuidance(
            quadrant=quadrant,
            should_scope_first=False,
            recommended_warmup_min=0,
            message=(
                f"Tarefa mecânica para seu nível: use o bloco de {profile.recommended_min_block_min} min "
                "com desafio de velocidade ou automação para manter o engajamento."
            ),
        )

    if quadrant == FlowQuadrant.APATHY:
        return EntryGuidance(
            quadrant=quadrant,
            should_scope_first=False,
            recommended_warmup_min=5,
            message=(
                "Energia/desafio baixos: comece com um micro-passo físico ou visual de 5 min "
                "(ex.: abrir o projeto e revisar as premissas) para ativar o momentum."
            ),
        )

    return EntryGuidance(
        quadrant=quadrant,
        should_scope_first=False,
        recommended_warmup_min=0,
        message=(
            f"Condições ideais de Flow em '{profile.name}'. "
            "Inicie o Flowmodoro e capture distrações no Parking Lot."
        ),
    )


def compute_break_plan(focused_seconds: int, profile_key: str) -> dict[str, object]:
    """Calcula pausa proporcional do Flowmodoro e alerta de fadiga visual."""
    if focused_seconds < 0:
        raise ValueError("Tempo focado não pode ser negativo.")

    profile = get_profile(profile_key)
    raw_break = round(focused_seconds * profile.break_ratio)

    if focused_seconds < 300:
        break_seconds = 60 if focused_seconds > 0 else 0
    else:
        break_seconds = max(180, min(1500, raw_break))

    eye_rest_needed = focused_seconds >= profile.eye_rest_threshold_min * 60
    return {
        "focused_seconds": focused_seconds,
        "recommended_break_seconds": break_seconds,
        "recommended_break_minutes": round(break_seconds / 60, 1),
        "eye_rest_recommended": eye_rest_needed,
        "eye_rest_message": (
            f"Sessão acima de {profile.eye_rest_threshold_min} min em {profile.name}: "
            "afaste o foco da tela/esquemático por alguns minutos (regra 20-20-20)."
            if eye_rest_needed
            else "Carga visual dentro do limite confortável."
        ),
    }


def elapsed_seconds_since(started_at_iso: str, now: datetime | None = None) -> int:
    """Calcula segundos decorridos desde um timestamp ISO-8601 UTC."""
    start_dt = datetime.fromisoformat(started_at_iso)
    if start_dt.tzinfo is None:
        start_dt = start_dt.replace(tzinfo=timezone.utc)
    current = now or datetime.now(timezone.utc)
    return max(0, int((current - start_dt).total_seconds()))
