"""Telemetria e diagnóstico de Flow para Engenharia Elétrica (com composição opcional por câmera)."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from typing import Any

from voltflow.core.flow_engine import classify_quadrant
from voltflow.core.models import (
    INTERRUPTION_LABELS,
    FlowQuadrant,
    FlowSession,
    InterruptionEvent,
)
from voltflow.core.profiles import ELECTRICAL_PROFILES
from voltflow.vision.camera_flow import CameraSample, summarize_camera_samples


def _clamp_scale(val: float) -> int:
    return max(1, min(5, int(round(val))))


def build_telemetry_summary(
    sessions: list[FlowSession],
    interruptions: list[InterruptionEvent],
    camera_samples: list[CameraSample] | None = None,
) -> dict[str, Any]:
    """Gera métricas agregadas de flow, perfil elétrico, horários e composição com câmera."""
    completed = [s for s in sessions if s.status == "completed"]
    total_focus_sec = sum(s.focused_seconds for s in completed)
    avg_focus_min = round((total_focus_sec / len(completed)) / 60, 1) if completed else 0.0

    rated = [s.flow_rating for s in completed if s.flow_rating is not None]
    avg_flow_rating = round(sum(rated) / len(rated), 2) if rated else None

    all_cam = camera_samples or []
    cam_by_session: dict[int, list[CameraSample]] = defaultdict(list)
    for sample in all_cam:
        if sample.session_id is not None:
            cam_by_session[sample.session_id].append(sample)

    ints_by_session: dict[int, int] = Counter(i.session_id for i in interruptions)

    scatter_points: list[dict[str, Any]] = []
    composed_quadrants: list[str] = []
    hybrid_scores: list[float] = []

    for s in completed:
        sid = s.id or -1
        sess_cams = cam_by_session.get(sid, [])
        sess_ints = ints_by_session.get(sid, 0)
        has_cam = len(sess_cams) > 0

        if has_cam:
            cam_sum = summarize_camera_samples(
                sess_cams,
                interruption_count=sess_ints,
                flow_rating=s.flow_rating,
            )
            presence_frac = (cam_sum["presence_pct"] or 0.0) / 100.0
            att = float(cam_sum["avg_attention"] or 0.0)
            fat = float(cam_sum["avg_fatigue"] or 0.0)
            # Índice de prontidão visual (0..1) mapeado para escala 1..5 para compor habilidade efetiva
            visual_factor = max(0.0, min(1.0, (att * 0.6 + presence_frac * 0.4) * (1.0 - 0.35 * fat)))
            cam_skill_5 = 1.0 + 4.0 * visual_factor
            composed_skill = round(max(1.0, min(5.0, 0.65 * s.skill + 0.35 * cam_skill_5)), 2)
            composed_quadrant = classify_quadrant(s.challenge, _clamp_scale(composed_skill)).value
            hybrid_score = cam_sum["hybrid_flow_score"]
            if hybrid_score is not None:
                hybrid_scores.append(float(hybrid_score))
        else:
            cam_sum = None
            composed_skill = float(s.skill)
            composed_quadrant = s.quadrant or FlowQuadrant.FLOW.value
            hybrid_score = None

        composed_quadrants.append(composed_quadrant)
        scatter_points.append(
            {
                "id": s.id,
                "title": s.title,
                "profile": s.profile_key,
                "challenge": s.challenge,
                "skill": s.skill,
                "composed_skill": composed_skill,
                "quadrant": composed_quadrant,
                "raw_quadrant": s.quadrant,
                "minutes": round(s.focused_seconds / 60, 1),
                "flow_rating": s.flow_rating,
                "has_camera_data": has_cam,
                "camera_sample_count": len(sess_cams),
                "hybrid_flow_score": hybrid_score,
                "presence_pct": cam_sum["presence_pct"] if cam_sum else None,
                "avg_attention": cam_sum["avg_attention"] if cam_sum else None,
                "avg_fatigue": cam_sum["avg_fatigue"] if cam_sum else None,
            }
        )

    quadrant_counts = Counter(composed_quadrants)
    flow_count = quadrant_counts.get(FlowQuadrant.FLOW.value, 0)
    flow_rate_pct = round((flow_count / len(completed)) * 100, 1) if completed else 0.0

    by_profile: dict[str, dict[str, Any]] = {}
    profile_buckets: dict[str, list[FlowSession]] = defaultdict(list)
    for s in completed:
        profile_buckets[s.profile_key].append(s)

    for key, items in profile_buckets.items():
        prof = ELECTRICAL_PROFILES.get(key)
        secs = sum(i.focused_seconds for i in items)
        ratings = [i.flow_rating for i in items if i.flow_rating is not None]
        by_profile[key] = {
            "name": prof.name if prof else key,
            "sessions": len(items),
            "focused_minutes": round(secs / 60, 1),
            "avg_flow_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
        }

    hour_focus_minutes: dict[int, float] = defaultdict(float)
    for s in completed:
        try:
            dt = datetime.fromisoformat(s.started_at).astimezone()
            hour_focus_minutes[dt.hour] += s.focused_seconds / 60
        except ValueError:
            continue

    peak_hour = None
    if hour_focus_minutes:
        best_h = max(hour_focus_minutes, key=lambda h: hour_focus_minutes[h])
        peak_hour = f"{best_h:02d}:00"

    interruption_counts = Counter(i.kind for i in interruptions)
    top_interruptions = [
        {
            "kind": kind,
            "label": INTERRUPTION_LABELS.get(kind, kind),
            "count": count,
        }
        for kind, count in interruption_counts.most_common()
    ]

    # Série cronológica (mais antiga -> mais recente) das últimas 30 amostras de câmera para gráfico
    ordered_cam = list(reversed(all_cam[:30]))
    camera_timeline = [
        {
            "id": c.id,
            "session_id": c.session_id,
            "face_detected": c.face_detected,
            "attention_pct": round(c.attention_score * 100, 1),
            "motion_pct": round(c.motion_score * 100, 1),
            "fatigue_pct": round(c.fatigue_score * 100, 1),
            "state_label": c.state_label,
            "created_at": c.created_at,
        }
        for c in ordered_cam
    ]

    overall_cam = summarize_camera_samples(
        all_cam,
        interruption_count=len(interruptions),
        flow_rating=int(round(avg_flow_rating)) if avg_flow_rating is not None else None,
    )

    recommendations = _generate_recommendations(
        completed=completed,
        flow_rate_pct=flow_rate_pct,
        top_interruptions=top_interruptions,
        by_profile=by_profile,
        overall_cam=overall_cam,
    )

    return {
        "total_sessions": len(completed),
        "total_focused_minutes": round(total_focus_sec / 60, 1),
        "avg_session_minutes": avg_focus_min,
        "avg_flow_rating": avg_flow_rating,
        "avg_hybrid_flow_score": round(sum(hybrid_scores) / len(hybrid_scores), 1) if hybrid_scores else overall_cam["hybrid_flow_score"],
        "flow_rate_pct": flow_rate_pct,
        "quadrants": {q.value: quadrant_counts.get(q.value, 0) for q in FlowQuadrant},
        "by_profile": by_profile,
        "peak_hour": peak_hour,
        "hour_focus_minutes": {
            f"{h:02d}h": round(hour_focus_minutes[h], 1)
            for h in sorted(hour_focus_minutes)
        },
        "total_interruptions": len(interruptions),
        "interruptions_by_kind": top_interruptions,
        "scatter_points": scatter_points,
        "camera_timeline": camera_timeline,
        "camera_overall": overall_cam,
        "recommendations": recommendations,
    }


def _generate_recommendations(
    completed: list[FlowSession],
    flow_rate_pct: float,
    top_interruptions: list[dict[str, Any]],
    by_profile: dict[str, dict[str, Any]],
    overall_cam: dict[str, Any],
) -> list[str]:
    """Gera recomendações práticas baseadas no histórico e sinais da câmera."""
    if not completed:
        if overall_cam["sample_count"] > 0:
            return [
                f"Câmera já registrou {overall_cam['sample_count']} amostras (Índice Híbrido: {overall_cam['hybrid_flow_score']}/100). Conclua uma sessão para cruzar no Mapa de Flow."
            ]
        return [
            "Complete sua primeira sessão para destravar o mapa Desafio x Habilidade e diagnóstico de interrupções."
        ]

    tips: list[str] = []
    if overall_cam["sample_count"] > 0:
        tips.append(f"[Câmera] {overall_cam['recommendation']}")

    if top_interruptions:
        top = top_interruptions[0]
        if top["kind"] == "falta_datasheet":
            tips.append(
                "Principal quebra de flow: falta de datasheet/parâmetros. Crie uma pasta local com os datasheets antes de abrir o CAD."
            )
        elif top["kind"] == "bancada_hardware":
            tips.append(
                "Muitas quebras em bancada: padronize um checklist rápido de pontas de prova, cabos e limites de fonte antes de energizar."
            )
        elif top["kind"] == "espera_simulacao":
            tips.append(
                "Esperas de simulação estão quebrando seu ritmo: agrupe validações em lote ou revise o Parking Lot durante a convergência."
            )
        else:
            tips.append(
                f"Maior ladrão de flow atual: '{top['label']}' ({top['count']} ocorrências). Proteja seu próximo bloco contra esse gatilho."
            )

    if flow_rate_pct < 50.0 and len(completed) >= 3:
        tips.append(
            "Menos da metade das sessões entrou no quadrante de Flow: reduza o escopo inicial ou eleve a clareza de entrada antes de iniciar o cronômetro."
        )

    if by_profile:
        best_profile = max(
            by_profile.values(),
            key=lambda p: p["focused_minutes"],
        )
        tips.append(
            f"Maior volume de imersão concentrado em '{best_profile['name']}' ({best_profile['focused_minutes']} min)."
        )

    return tips
