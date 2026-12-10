"""Persistência local em SQLite para sessões, snapshots, parking lot, interrupções e cálculos."""

from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any

from voltflow.core.flow_engine import (
    classify_quadrant,
    compute_break_plan,
    elapsed_seconds_since,
    validate_scale,
)
from voltflow.core.models import (
    BenchCalculationLog,
    FlowSession,
    InterruptionEvent,
    InterruptionKind,
    ParkingItem,
    utc_now_iso,
)
from voltflow.core.profiles import get_profile
from voltflow.vision.camera_flow import CameraSample, classify_camera_state


def default_db_path() -> Path:
    """Retorna o caminho padrão do banco SQLite em ~/.voltflow/voltflow.db."""
    return Path.home() / ".voltflow" / "voltflow.db"


class FlowRepository:
    """Repositório thread-safe em SQLite para o VoltFlow."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self._lock = threading.RLock()
        if db_path is None:
            resolved = default_db_path()
            resolved.parent.mkdir(parents=True, exist_ok=True)
            target = str(resolved)
        elif str(db_path) == ":memory:":
            target = ":memory:"
        else:
            resolved = Path(db_path)
            resolved.parent.mkdir(parents=True, exist_ok=True)
            target = str(resolved)

        self.db_path = target
        self._conn = sqlite3.connect(target, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def close(self) -> None:
        """Fecha a conexão SQLite."""
        with self._lock:
            self._conn.close()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(
                """
                PRAGMA foreign_keys = ON;

                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    profile_key TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    ended_at TEXT,
                    focused_seconds INTEGER NOT NULL DEFAULT 0,
                    recommended_break_seconds INTEGER NOT NULL DEFAULT 0,
                    challenge INTEGER NOT NULL,
                    skill INTEGER NOT NULL,
                    clarity INTEGER NOT NULL,
                    flow_rating INTEGER,
                    quadrant TEXT NOT NULL,
                    premises TEXT NOT NULL DEFAULT '',
                    where_stopped TEXT NOT NULL DEFAULT '',
                    next_step TEXT NOT NULL DEFAULT '',
                    blocker TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'active'
                );

                CREATE TABLE IF NOT EXISTS parking_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    content TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'pendencia',
                    resolved INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS interruptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    kind TEXT NOT NULL,
                    note TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS calculations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    tool_name TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    inputs_json TEXT NOT NULL,
                    outputs_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE SET NULL
                );

                CREATE TABLE IF NOT EXISTS bench_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS camera_samples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    face_detected INTEGER NOT NULL,
                    attention_score REAL NOT NULL,
                    motion_score REAL NOT NULL,
                    fatigue_score REAL NOT NULL,
                    state_label TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE CASCADE
                );
                """
            )
            self._conn.commit()

    @staticmethod
    def _row_to_session(row: sqlite3.Row) -> FlowSession:
        return FlowSession(
            id=row["id"],
            title=row["title"],
            profile_key=row["profile_key"],
            started_at=row["started_at"],
            ended_at=row["ended_at"],
            focused_seconds=row["focused_seconds"],
            recommended_break_seconds=row["recommended_break_seconds"],
            challenge=row["challenge"],
            skill=row["skill"],
            clarity=row["clarity"],
            flow_rating=row["flow_rating"],
            quadrant=row["quadrant"],
            premises=row["premises"],
            where_stopped=row["where_stopped"],
            next_step=row["next_step"],
            blocker=row["blocker"],
            status=row["status"],
        )

    def get_active_session(self) -> FlowSession | None:
        """Retorna a sessão ativa no momento, se existir."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM sessions WHERE status = 'active' ORDER BY id DESC LIMIT 1"
            ).fetchone()
            return self._row_to_session(row) if row else None

    def get_session(self, session_id: int) -> FlowSession | None:
        """Busca sessão por ID."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            return self._row_to_session(row) if row else None

    def get_last_completed_session(self) -> FlowSession | None:
        """Retorna a última sessão finalizada (para snapshot de retomada)."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM sessions WHERE status = 'completed' ORDER BY id DESC LIMIT 1"
            ).fetchone()
            return self._row_to_session(row) if row else None

    def list_sessions(self, limit: int = 100) -> list[FlowSession]:
        """Lista sessões mais recentes."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM sessions ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [self._row_to_session(r) for r in rows]

    def start_session(
        self,
        title: str,
        profile_key: str,
        challenge: int = 3,
        skill: int = 3,
        clarity: int = 4,
        premises: str = "",
        started_at: str | None = None,
    ) -> FlowSession:
        """Inicia nova sessão de Flowmodoro após validar perfil e escala."""
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Informe um título objetivo para a sessão.")
        get_profile(profile_key)
        validate_scale(challenge, "challenge")
        validate_scale(skill, "skill")
        validate_scale(clarity, "clarity")
        quadrant = classify_quadrant(challenge, skill).value
        now_iso = started_at or utc_now_iso()

        with self._lock:
            if self.get_active_session() is not None:
                raise ValueError("Já existe uma sessão ativa. Finalize-a antes de iniciar outra.")
            cur = self._conn.execute(
                """
                INSERT INTO sessions (
                    title, profile_key, started_at, challenge, skill, clarity,
                    quadrant, premises, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')
                """,
                (
                    clean_title,
                    profile_key.strip().lower(),
                    now_iso,
                    challenge,
                    skill,
                    clarity,
                    quadrant,
                    premises.strip(),
                ),
            )
            self._conn.commit()
            return self.get_session(int(cur.lastrowid))  # type: ignore[return-value]

    def stop_session(
        self,
        where_stopped: str = "",
        next_step: str = "",
        blocker: str = "",
        flow_rating: int | None = None,
        focused_seconds_override: int | None = None,
        session_id: int | None = None,
    ) -> FlowSession:
        """Encerra a sessão ativa (ou especificada) salvando o snapshot mental."""
        if flow_rating is not None:
            validate_scale(flow_rating, "flow_rating")

        with self._lock:
            session = (
                self.get_session(session_id)
                if session_id is not None
                else self.get_active_session()
            )
            if session is None or session.id is None:
                raise ValueError("Nenhuma sessão ativa encontrada para encerrar.")
            if session.status != "active":
                raise ValueError(f"A sessão #{session.id} já foi finalizada.")

            focused_sec = (
                max(0, int(focused_seconds_override))
                if focused_seconds_override is not None
                else elapsed_seconds_since(session.started_at)
            )
            break_plan = compute_break_plan(focused_sec, session.profile_key)
            ended_iso = utc_now_iso()

            self._conn.execute(
                """
                UPDATE sessions
                SET ended_at = ?,
                    focused_seconds = ?,
                    recommended_break_seconds = ?,
                    flow_rating = ?,
                    where_stopped = ?,
                    next_step = ?,
                    blocker = ?,
                    status = 'completed'
                WHERE id = ?
                """,
                (
                    ended_iso,
                    focused_sec,
                    int(break_plan["recommended_break_seconds"]),
                    flow_rating,
                    where_stopped.strip(),
                    next_step.strip(),
                    blocker.strip(),
                    session.id,
                ),
            )
            self._conn.commit()
            return self.get_session(session.id)  # type: ignore[return-value]

    def add_parking_item(
        self,
        content: str,
        category: str = "pendencia",
        session_id: int | None = None,
    ) -> ParkingItem:
        """Captura uma distração ou pendência no Parking Lot."""
        clean = content.strip()
        if not clean:
            raise ValueError("O item do Parking Lot não pode ser vazio.")

        with self._lock:
            if session_id is None:
                active = self.get_active_session()
                session_id = active.id if active else None
            now_iso = utc_now_iso()
            cur = self._conn.execute(
                """
                INSERT INTO parking_items (session_id, content, category, resolved, created_at)
                VALUES (?, ?, ?, 0, ?)
                """,
                (session_id, clean, category.strip() or "pendencia", now_iso),
            )
            self._conn.commit()
            return ParkingItem(
                id=int(cur.lastrowid),
                session_id=session_id,
                content=clean,
                category=category.strip() or "pendencia",
                resolved=False,
                created_at=now_iso,
            )

    def list_parking_items(self, include_resolved: bool = True) -> list[ParkingItem]:
        """Lista itens do Parking Lot."""
        with self._lock:
            query = "SELECT * FROM parking_items"
            if not include_resolved:
                query += " WHERE resolved = 0"
            query += " ORDER BY resolved ASC, id DESC"
            rows = self._conn.execute(query).fetchall()
            return [
                ParkingItem(
                    id=r["id"],
                    session_id=r["session_id"],
                    content=r["content"],
                    category=r["category"],
                    resolved=bool(r["resolved"]),
                    created_at=r["created_at"],
                )
                for r in rows
            ]

    def toggle_parking_resolved(self, item_id: int) -> ParkingItem:
        """Alterna estado resolvido/pendente de um item do Parking Lot."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM parking_items WHERE id = ?", (item_id,)
            ).fetchone()
            if row is None:
                raise ValueError(f"Item #{item_id} não encontrado no Parking Lot.")
            new_state = 0 if row["resolved"] else 1
            self._conn.execute(
                "UPDATE parking_items SET resolved = ? WHERE id = ?", (new_state, item_id)
            )
            self._conn.commit()
            return ParkingItem(
                id=row["id"],
                session_id=row["session_id"],
                content=row["content"],
                category=row["category"],
                resolved=bool(new_state),
                created_at=row["created_at"],
            )

    def log_interruption(
        self,
        kind: str,
        note: str = "",
        session_id: int | None = None,
    ) -> InterruptionEvent:
        """Registra interrupção vinculada à sessão ativa."""
        valid_kinds = {k.value for k in InterruptionKind}
        if kind not in valid_kinds:
            raise ValueError(f"Tipo de interrupção inválido '{kind}'. Opções: {sorted(valid_kinds)}")

        with self._lock:
            if session_id is None:
                active = self.get_active_session()
                if active is None or active.id is None:
                    raise ValueError("Nenhuma sessão ativa para registrar interrupção.")
                session_id = active.id
            now_iso = utc_now_iso()
            cur = self._conn.execute(
                """
                INSERT INTO interruptions (session_id, kind, note, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, kind, note.strip(), now_iso),
            )
            self._conn.commit()
            return InterruptionEvent(
                id=int(cur.lastrowid),
                session_id=session_id,
                kind=kind,
                note=note.strip(),
                created_at=now_iso,
            )

    def list_interruptions(self, session_id: int | None = None) -> list[InterruptionEvent]:
        """Lista interrupções registradas."""
        with self._lock:
            if session_id is not None:
                rows = self._conn.execute(
                    "SELECT * FROM interruptions WHERE session_id = ? ORDER BY id DESC",
                    (session_id,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM interruptions ORDER BY id DESC"
                ).fetchall()
            return [
                InterruptionEvent(
                    id=r["id"],
                    session_id=r["session_id"],
                    kind=r["kind"],
                    note=r["note"],
                    created_at=r["created_at"],
                )
                for r in rows
            ]

    def add_bench_note(self, content: str, session_id: int | None = None) -> dict[str, Any]:
        """Salva uma anotação rápida de bancada/medição na sessão ativa."""
        clean = content.strip()
        if not clean:
            raise ValueError("A anotação de bancada não pode ser vazia.")
        with self._lock:
            if session_id is None:
                active = self.get_active_session()
                if active is None or active.id is None:
                    raise ValueError("Nenhuma sessão ativa para salvar nota de bancada.")
                session_id = active.id
            now_iso = utc_now_iso()
            cur = self._conn.execute(
                "INSERT INTO bench_notes (session_id, content, created_at) VALUES (?, ?, ?)",
                (session_id, clean, now_iso),
            )
            self._conn.commit()
            return {
                "id": int(cur.lastrowid),
                "session_id": session_id,
                "content": clean,
                "created_at": now_iso,
            }

    def list_bench_notes(self, session_id: int) -> list[dict[str, Any]]:
        """Lista anotações de bancada de uma sessão."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM bench_notes WHERE session_id = ? ORDER BY id ASC",
                (session_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def log_calculation(
        self,
        tool_name: str,
        summary: str,
        inputs: dict[str, Any],
        outputs: dict[str, Any],
        session_id: int | None = None,
    ) -> BenchCalculationLog:
        """Registra cálculo elétrico no caderno técnico (vinculado à sessão ativa se houver)."""
        with self._lock:
            if session_id is None:
                active = self.get_active_session()
                session_id = active.id if active else None
            now_iso = utc_now_iso()
            cur = self._conn.execute(
                """
                INSERT INTO calculations (session_id, tool_name, summary, inputs_json, outputs_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    tool_name,
                    summary,
                    json.dumps(inputs, ensure_ascii=False),
                    json.dumps(outputs, ensure_ascii=False),
                    now_iso,
                ),
            )
            self._conn.commit()
            return BenchCalculationLog(
                id=int(cur.lastrowid),
                session_id=session_id,
                tool_name=tool_name,
                summary=summary,
                inputs=inputs,
                outputs=outputs,
                created_at=now_iso,
            )

    def list_calculations(self, session_id: int | None = None, limit: int = 30) -> list[BenchCalculationLog]:
        """Lista cálculos realizados in-flow."""
        with self._lock:
            if session_id is not None:
                rows = self._conn.execute(
                    "SELECT * FROM calculations WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                    (session_id, limit),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM calculations ORDER BY id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [
                BenchCalculationLog(
                    id=r["id"],
                    session_id=r["session_id"],
                    tool_name=r["tool_name"],
                    summary=r["summary"],
                    inputs=json.loads(r["inputs_json"]),
                    outputs=json.loads(r["outputs_json"]),
                    created_at=r["created_at"],
                )
                for r in rows
            ]

    def log_camera_sample(
        self,
        face_detected: bool,
        attention_score: float,
        motion_score: float,
        fatigue_score: float,
        session_id: int | None = None,
    ) -> CameraSample:
        """Registra amostra numérica da câmera (nunca armazena imagens/vídeo)."""
        att = max(0.0, min(1.0, float(attention_score)))
        mot = max(0.0, min(1.0, float(motion_score)))
        fat = max(0.0, min(1.0, float(fatigue_score)))
        label = classify_camera_state(bool(face_detected), att, mot, fat)

        with self._lock:
            if session_id is None:
                active = self.get_active_session()
                session_id = active.id if active else None
            now_iso = utc_now_iso()
            cur = self._conn.execute(
                """
                INSERT INTO camera_samples (
                    session_id, face_detected, attention_score, motion_score,
                    fatigue_score, state_label, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (session_id, 1 if face_detected else 0, att, mot, fat, label, now_iso),
            )
            self._conn.commit()
            return CameraSample(
                id=int(cur.lastrowid),
                session_id=session_id,
                face_detected=bool(face_detected),
                attention_score=round(att, 3),
                motion_score=round(mot, 3),
                fatigue_score=round(fat, 3),
                state_label=label,
                created_at=now_iso,
            )

    def list_camera_samples(
        self,
        session_id: int | None = None,
        limit: int = 200,
    ) -> list[CameraSample]:
        """Lista amostras numéricas registradas pela câmera."""
        with self._lock:
            if session_id is not None:
                rows = self._conn.execute(
                    "SELECT * FROM camera_samples WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                    (session_id, limit),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM camera_samples ORDER BY id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [
                CameraSample(
                    id=r["id"],
                    session_id=r["session_id"],
                    face_detected=bool(r["face_detected"]),
                    attention_score=r["attention_score"],
                    motion_score=r["motion_score"],
                    fatigue_score=r["fatigue_score"],
                    state_label=r["state_label"],
                    created_at=r["created_at"],
                )
                for r in rows
            ]
