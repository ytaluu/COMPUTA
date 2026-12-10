"""Análise local de sinais de câmera para estimativa complementar de atenção, fadiga e flow."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from voltflow.core.models import utc_now_iso


@dataclass
class CameraSample:
    """Amostra numérica efêmera derivada da câmera (sem armazenar imagem/vídeo)."""

    id: int | None
    session_id: int | None
    face_detected: bool
    attention_score: float
    motion_score: float
    fatigue_score: float
    state_label: str
    created_at: str = field(default_factory=utc_now_iso)


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def classify_camera_state(
    face_detected: bool,
    attention_score: float,
    motion_score: float,
    fatigue_score: float,
) -> str:
    """Classifica o estado momentâneo a partir dos sinais numéricos da câmera."""
    att = _clamp01(attention_score)
    mot = _clamp01(motion_score)
    fat = _clamp01(fatigue_score)

    if not face_detected:
        return "ausente"
    if fat >= 0.65:
        return "fadiga_visual"
    if att >= 0.65 and mot <= 0.45:
        return "foco_estavel"
    return "agitacao_distracao"


def summarize_camera_samples(
    samples: list[CameraSample],
    interruption_count: int = 0,
    flow_rating: int | None = None,
) -> dict[str, Any]:
    """Agrega amostras da câmera e calcula um Índice Híbrido de Flow (0–100)."""
    if not samples:
        return {
            "sample_count": 0,
            "presence_pct": None,
            "avg_attention": None,
            "avg_motion": None,
            "avg_fatigue": None,
            "dominant_state": None,
            "fatigue_alerts": 0,
            "hybrid_flow_score": None,
            "recommendation": "Ative a câmera opcional na aba 'Câmera Flow' para capturar sinais complementares.",
        }

    total = len(samples)
    present = [s for s in samples if s.face_detected]
    presence_pct = round((len(present) / total) * 100.0, 1)

    avg_attention = round(sum(s.attention_score for s in samples) / total, 3)
    avg_motion = round(sum(s.motion_score for s in samples) / total, 3)
    avg_fatigue = round(sum(s.fatigue_score for s in samples) / total, 3)
    fatigue_alerts = sum(1 for s in samples if s.state_label == "fadiga_visual")

    state_counts: dict[str, int] = {}
    for s in samples:
        state_counts[s.state_label] = state_counts.get(s.state_label, 0) + 1
    dominant_state = max(state_counts, key=lambda k: state_counts[k])

    # Índice híbrido (0-100): combina presença/atenção estável, baixa fadiga, poucas quebras e autoavaliação
    stability_component = max(0.0, avg_attention * (1.0 - 0.5 * avg_motion))
    fatigue_penalty = 0.25 * avg_fatigue
    interruption_penalty = min(0.25, interruption_count * 0.06)
    visual_component = max(0.0, (presence_pct / 100.0) * 0.45 + stability_component * 0.55 - fatigue_penalty)

    if flow_rating is not None:
        subjective_norm = (flow_rating - 1) / 4.0
        raw_score = 0.55 * visual_component + 0.45 * subjective_norm - interruption_penalty
    else:
        raw_score = visual_component - interruption_penalty

    hybrid_flow_score = round(max(0.0, min(100.0, raw_score * 100.0)), 1)

    if fatigue_alerts >= max(2, total // 4) or avg_fatigue >= 0.6:
        rec = "Sinais de fadiga visual detectados pela câmera: faça uma pausa longe da tela antes do próximo bloco."
    elif presence_pct < 60.0:
        rec = "Alta taxa de ausência da bancada/tela: verifique se houve interrupções físicas não registradas."
    elif avg_motion > 0.55:
        rec = "Agitação motora elevada durante a sessão: pode indicar desconforto, tédio ou bloqueio técnico."
    else:
        rec = "Postura e atenção visual estáveis — ótimo complemento ao estado de flow."

    return {
        "sample_count": total,
        "presence_pct": presence_pct,
        "avg_attention": avg_attention,
        "avg_motion": avg_motion,
        "avg_fatigue": avg_fatigue,
        "dominant_state": dominant_state,
        "fatigue_alerts": fatigue_alerts,
        "hybrid_flow_score": hybrid_flow_score,
        "recommendation": rec,
    }


def is_opencv_available() -> bool:
    """Verifica se opencv-python (cv2) está instalado para captura nativa via terminal."""
    try:
        import cv2  # noqa: F401
        return True
    except ImportError:
        return False


def run_opencv_camera_probe(
    camera_index: int = 0,
    duration_sec: int = 10,
    interval_sec: float = 2.0,
) -> list[CameraSample]:
    """Executa amostragem local opcional via OpenCV (caso cv2 esteja instalado)."""
    try:
        import time
        import cv2
    except ImportError as exc:
        raise RuntimeError(
            "opencv-python não está instalado. Use o sensor da aba 'Câmera Flow' no navegador "
            "(funciona sem dependências) ou instale opencv-python para captura nativa."
        ) from exc

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Não foi possível abrir a câmera local (índice {camera_index}).")

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_eye.xml"
    )

    samples: list[CameraSample] = []
    prev_gray = None
    deadline = time.monotonic() + max(1, duration_sec)

    try:
        while time.monotonic() < deadline:
            ok, frame = cap.read()
            if not ok:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(60, 60))
            face_detected = len(faces) > 0

            motion_score = 0.0
            if prev_gray is not None:
                diff = cv2.absdiff(gray, prev_gray)
                motion_score = _clamp01(float(diff.mean()) / 28.0)
            prev_gray = gray

            fatigue_score = 0.0
            attention_score = 0.0
            if face_detected:
                x, y, w, h = faces[0]
                roi = gray[y : y + h, x : x + w]
                eyes = eye_cascade.detectMultiScale(roi, scaleFactor=1.1, minNeighbors=4)
                fatigue_score = 0.65 if len(eyes) == 0 else 0.15
                frame_cx = gray.shape[1] / 2.0
                face_cx = x + w / 2.0
                center_offset = abs(face_cx - frame_cx) / max(1.0, frame_cx)
                attention_score = _clamp01(1.0 - center_offset * 1.1)

            label = classify_camera_state(face_detected, attention_score, motion_score, fatigue_score)
            samples.append(
                CameraSample(
                    id=None,
                    session_id=None,
                    face_detected=face_detected,
                    attention_score=round(attention_score, 3),
                    motion_score=round(motion_score, 3),
                    fatigue_score=round(fatigue_score, 3),
                    state_label=label,
                )
            )
            time.sleep(max(0.2, interval_sec))
    finally:
        cap.release()

    return samples
