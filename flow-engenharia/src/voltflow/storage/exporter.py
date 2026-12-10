"""Exportação do Diário Técnico de Sessão em Markdown."""

from __future__ import annotations

from typing import Any

from voltflow.core.models import (
    INTERRUPTION_LABELS,
    BenchCalculationLog,
    FlowSession,
    InterruptionEvent,
    ParkingItem,
)
from voltflow.core.profiles import ELECTRICAL_PROFILES
from voltflow.vision.camera_flow import CameraSample, summarize_camera_samples


def export_session_markdown(
    session: FlowSession,
    notes: list[dict[str, Any]],
    calculations: list[BenchCalculationLog],
    parking_items: list[ParkingItem],
    interruptions: list[InterruptionEvent],
    camera_samples: list[CameraSample] | None = None,
) -> str:
    """Gera um diário técnico em Markdown pronto para documentação de projeto."""
    profile = ELECTRICAL_PROFILES.get(session.profile_key)
    profile_name = profile.name if profile else session.profile_key
    focus_min = round(session.focused_seconds / 60, 1)
    break_min = round(session.recommended_break_seconds / 60, 1)

    lines: list[str] = [
        f"# Diário Técnico VoltFlow — {session.title}",
        "",
        f"- **Sessão:** #{session.id}",
        f"- **Perfil Elétrico:** {profile_name}",
        f"- **Status:** {session.status}",
        f"- **Início (UTC):** {session.started_at}",
        f"- **Fim (UTC):** {session.ended_at or 'Em andamento'}",
        f"- **Tempo em Imersão:** {focus_min} min (pausa sugerida: {break_min} min)",
        (
            f"- **Calibragem Flow:** Desafio {session.challenge}/5 | Habilidade {session.skill}/5 | "
            f"Clareza {session.clarity}/5 | Quadrante: `{session.quadrant}`"
        ),
    ]

    if session.flow_rating is not None:
        lines.append(f"- **Avaliação Subjetiva de Flow:** {session.flow_rating}/5")

    if session.premises:
        lines.extend(["", "## Premissas & Parâmetros Ativos", session.premises])

    lines.extend(["", "## Snapshot de Retomada"])
    lines.append(f"- **Onde parei:** {session.where_stopped or '—'}")
    lines.append(f"- **Próximo passo exato:** {session.next_step or '—'}")
    lines.append(f"- **Bloqueio atual:** {session.blocker or 'Nenhum'}")

    lines.extend(["", "## Cálculos Realizados In-Flow"])
    if calculations:
        for calc in reversed(calculations):
            lines.append(f"- **[{calc.tool_name}]** {calc.summary} *({calc.created_at})*")
    else:
        lines.append("- Nenhum cálculo registrado nesta sessão.")

    lines.extend(["", "## Anotações de Bancada & Hipóteses"])
    if notes:
        for note in notes:
            lines.append(f"- {note['content']} *({note['created_at']})*")
    else:
        lines.append("- Nenhuma anotação registrada.")

    lines.extend(["", "## Parking Lot Capturado"])
    if parking_items:
        for item in parking_items:
            mark = "x" if item.resolved else " "
            lines.append(f"- [{mark}] ({item.category}) {item.content}")
    else:
        lines.append("- Nenhum item capturado.")

    lines.extend(["", "## Interrupções Registradas"])
    if interruptions:
        for ev in interruptions:
            label = INTERRUPTION_LABELS.get(ev.kind, ev.kind)
            extra = f" — {ev.note}" if ev.note else ""
            lines.append(f"- {label}{extra} *({ev.created_at})*")
    else:
        lines.append("- Nenhuma interrupção registrada (imersão limpa).")

    if camera_samples:
        cam_sum = summarize_camera_samples(
            camera_samples,
            interruption_count=len(interruptions),
            flow_rating=session.flow_rating,
        )
        lines.extend(["", "## Sinais da Câmera (Local / Opcional)"])
        lines.append(f"- **Amostras coletadas:** {cam_sum['sample_count']}")
        lines.append(f"- **Presença na tela/bancada:** {cam_sum['presence_pct']}%")
        lines.append(f"- **Atenção média:** {cam_sum['avg_attention']} | **Fadiga média:** {cam_sum['avg_fatigue']}")
        lines.append(f"- **Índice Híbrido de Flow:** {cam_sum['hybrid_flow_score']}/100")
        lines.append(f"- **Observação:** {cam_sum['recommendation']}")

    lines.append("")
    return "\n".join(lines)
