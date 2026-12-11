"""Servidor Web local do VoltFlow (ThreadingHTTPServer + API REST JSON + áudio WAV)."""

from __future__ import annotations

import json
import re
import time
import webbrowser
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse

from voltflow.audio.noise import generate_noise_wav_bytes
from voltflow.core.analytics import build_telemetry_summary
from voltflow.core.flow_engine import elapsed_seconds_since
from voltflow.core.models import INTERRUPTION_LABELS
from voltflow.core.profiles import list_profiles
from voltflow.ee_toolkit.calculators import (
    calc_ac_power,
    calc_ohm,
    calc_pfc_capacitor,
    calc_rc_rl,
    calc_voltage_divider,
    calc_voltage_drop,
    convert_units,
)
from voltflow.storage.exporter import export_session_markdown
from voltflow.storage.repository import FlowRepository
from voltflow.ui.web_assets import WORKBENCH_HTML
from voltflow.vision.camera_flow import summarize_camera_samples


class VoltFlowWebApp:
    """Roteador HTTP/JSON desacoplado do socket para facilitar testes e manutenção."""

    def __init__(self, repo: FlowRepository) -> None:
        self.repo = repo
        self.audio_cache: dict[str, bytes] = {}
        # Ganchos usados pelo app standalone (duplo clique); ficam inertes no modo `web` normal.
        self.hud_opener: Callable[[], bool] | None = None
        self.last_ping: float = time.monotonic()

    @staticmethod
    def _json_response(status: int, payload: Any) -> tuple[int, str, bytes]:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        return status, "application/json; charset=utf-8", raw

    def build_state_payload(self) -> dict[str, Any]:
        active = self.repo.get_active_session()
        sessions = self.repo.list_sessions(limit=200)
        interruptions = self.repo.list_interruptions()
        parking = self.repo.list_parking_items(include_resolved=True)
        calcs = self.repo.list_calculations(limit=20)
        notes = self.repo.list_bench_notes(active.id) if active and active.id else []
        last_completed = self.repo.get_last_completed_session()
        elapsed = elapsed_seconds_since(active.started_at) if active else 0
        all_cam_samples = self.repo.list_camera_samples(limit=500)
        cam_samples = (
            [c for c in all_cam_samples if c.session_id == active.id]
            if active and active.id
            else all_cam_samples[:200]
        )
        cam_interruptions = (
            len(self.repo.list_interruptions(session_id=active.id))
            if active and active.id
            else len(interruptions)
        )
        cam_summary = summarize_camera_samples(
            cam_samples,
            interruption_count=cam_interruptions,
            flow_rating=None,
        )

        return {
            "profiles": [asdict(p) for p in list_profiles()],
            "interruptions_catalog": INTERRUPTION_LABELS,
            "active_session": asdict(active) if active else None,
            "elapsed_seconds": elapsed,
            "last_snapshot": asdict(last_completed) if last_completed else None,
            "parking_items": [asdict(p) for p in parking],
            "calculations": [asdict(c) for c in calcs],
            "bench_notes": notes,
            "recent_sessions": [asdict(s) for s in sessions[:15]],
            "telemetry": build_telemetry_summary(
                sessions, interruptions, camera_samples=all_cam_samples
            ),
            "camera_summary": cam_summary,
        }

    def handle(self, method: str, raw_path: str, raw_body: bytes = b"") -> tuple[int, str, bytes]:
        path = urlparse(raw_path).path
        if method == "GET":
            return self._handle_get(path)
        if method == "POST":
            return self._handle_post(path, raw_body)
        return self._json_response(HTTPStatus.METHOD_NOT_ALLOWED, {"error": "Método não suportado."})

    def _handle_get(self, path: str) -> tuple[int, str, bytes]:
        if path == "/":
            return HTTPStatus.OK, "text/html; charset=utf-8", WORKBENCH_HTML.encode("utf-8")

        if path == "/api/state":
            return self._json_response(HTTPStatus.OK, self.build_state_payload())

        if path == "/api/ping":
            self.last_ping = time.monotonic()
            return self._json_response(HTTPStatus.OK, {"app": "voltflow", "ok": True})

        if path in {"/api/audio/brown.wav", "/api/audio/pink.wav"}:
            kind = "brown" if path.endswith("brown.wav") else "pink"
            if kind not in self.audio_cache:
                self.audio_cache[kind] = generate_noise_wav_bytes(kind=kind, duration_sec=8.0)
            return HTTPStatus.OK, "audio/wav", self.audio_cache[kind]

        match_export = re.fullmatch(r"/api/session/(\d+)/export", path)
        if match_export:
            sid = int(match_export.group(1))
            session = self.repo.get_session(sid)
            if session is None:
                return self._json_response(HTTPStatus.NOT_FOUND, {"error": f"Sessão #{sid} não encontrada."})
            notes = self.repo.list_bench_notes(sid)
            calcs = self.repo.list_calculations(session_id=sid, limit=100)
            parking = [
                p for p in self.repo.list_parking_items(include_resolved=True)
                if p.session_id == sid
            ]
            interruptions = self.repo.list_interruptions(session_id=sid)
            cam_samples = self.repo.list_camera_samples(session_id=sid, limit=500)
            md = export_session_markdown(
                session, notes, calcs, parking, interruptions, camera_samples=cam_samples
            )
            return HTTPStatus.OK, "text/markdown; charset=utf-8", md.encode("utf-8")

        return self._json_response(HTTPStatus.NOT_FOUND, {"error": f"Rota '{path}' não encontrada."})

    def _handle_post(self, path: str, raw_body: bytes) -> tuple[int, str, bytes]:
        try:
            text = raw_body.decode("utf-8")
            body = json.loads(text) if text.strip() else {}

            if path == "/api/hud/open":
                if self.hud_opener is None:
                    return self._json_response(
                        HTTPStatus.NOT_IMPLEMENTED,
                        {"error": "Abertura do HUD indisponível neste modo. Use: python -m voltflow hud"},
                    )
                return self._json_response(HTTPStatus.OK, {"opened": bool(self.hud_opener())})

            if path == "/api/session/start":
                session = self.repo.start_session(
                    title=str(body.get("title", "")),
                    profile_key=str(body.get("profile_key", "calculo")),
                    challenge=int(body.get("challenge", 3)),
                    skill=int(body.get("skill", 3)),
                    clarity=int(body.get("clarity", 4)),
                    premises=str(body.get("premises", "")),
                )
                return self._json_response(HTTPStatus.CREATED, {"session": asdict(session)})

            if path == "/api/session/stop":
                session = self.repo.stop_session(
                    where_stopped=str(body.get("where_stopped", "")),
                    next_step=str(body.get("next_step", "")),
                    blocker=str(body.get("blocker", "")),
                    flow_rating=(
                        int(body["flow_rating"]) if body.get("flow_rating") is not None else None
                    ),
                    focused_seconds_override=(
                        int(body["focused_seconds_override"])
                        if body.get("focused_seconds_override") is not None
                        else None
                    ),
                )
                return self._json_response(HTTPStatus.OK, {"session": asdict(session)})

            if path == "/api/parking":
                item = self.repo.add_parking_item(
                    content=str(body.get("content", "")),
                    category=str(body.get("category", "pendencia")),
                )
                return self._json_response(HTTPStatus.CREATED, {"item": asdict(item)})

            match_toggle = re.fullmatch(r"/api/parking/(\d+)/toggle", path)
            if match_toggle:
                item = self.repo.toggle_parking_resolved(int(match_toggle.group(1)))
                return self._json_response(HTTPStatus.OK, {"item": asdict(item)})

            if path == "/api/interruption":
                ev = self.repo.log_interruption(
                    kind=str(body.get("kind", "outro")),
                    note=str(body.get("note", "")),
                )
                return self._json_response(HTTPStatus.CREATED, {"interruption": asdict(ev)})

            if path == "/api/note":
                note = self.repo.add_bench_note(content=str(body.get("content", "")))
                return self._json_response(HTTPStatus.CREATED, {"note": note})

            if path == "/api/camera/sample":
                sample = self.repo.log_camera_sample(
                    face_detected=bool(body.get("face_detected", False)),
                    attention_score=float(body.get("attention_score", 0.0)),
                    motion_score=float(body.get("motion_score", 0.0)),
                    fatigue_score=float(body.get("fatigue_score", 0.0)),
                )
                samples = self.repo.list_camera_samples(session_id=sample.session_id, limit=200)
                int_count = (
                    len(self.repo.list_interruptions(session_id=sample.session_id))
                    if sample.session_id
                    else 0
                )
                summary = summarize_camera_samples(samples, interruption_count=int_count)
                return self._json_response(
                    HTTPStatus.CREATED,
                    {"sample": asdict(sample), "summary": summary},
                )

            if path.startswith("/api/calc/"):
                tool = path.removeprefix("/api/calc/")
                result = self._execute_calc(tool, body)
                self.repo.log_calculation(
                    tool_name=tool,
                    summary=str(result["summary"]),
                    inputs=body,
                    outputs=result,
                )
                return self._json_response(HTTPStatus.OK, result)

            return self._json_response(HTTPStatus.NOT_FOUND, {"error": f"Rota '{path}' não encontrada."})
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            return self._json_response(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    @staticmethod
    def _execute_calc(tool: str, body: dict[str, Any]) -> dict[str, Any]:
        if tool == "ohm":
            return calc_ohm(
                voltage=body.get("voltage"),
                current=body.get("current"),
                resistance=body.get("resistance"),
            )
        if tool == "ac_power":
            return calc_ac_power(
                voltage=float(body["voltage"]),
                current=float(body["current"]),
                power_factor=float(body.get("power_factor", 1.0)),
                three_phase=bool(body.get("three_phase", False)),
            )
        if tool == "pfc":
            return calc_pfc_capacitor(
                active_power_kw=float(body["active_power_kw"]),
                pf_initial=float(body["pf_initial"]),
                pf_target=float(body["pf_target"]),
                voltage_v=float(body["voltage_v"]),
                freq_hz=float(body.get("freq_hz", 60.0)),
                three_phase=bool(body.get("three_phase", True)),
            )
        if tool == "divider":
            return calc_voltage_divider(
                vin=float(body["vin"]),
                r1_ohm=float(body["r1_ohm"]),
                r2_ohm=float(body["r2_ohm"]),
                r_load_ohm=body.get("r_load_ohm"),
            )
        if tool == "rc_rl":
            return calc_rc_rl(
                r_ohm=float(body["r_ohm"]),
                c_uf=body.get("c_uf"),
                l_mh=body.get("l_mh"),
            )
        if tool == "voltage_drop":
            return calc_voltage_drop(
                current_a=float(body["current_a"]),
                length_m=float(body["length_m"]),
                voltage_v=float(body["voltage_v"]),
                section_mm2=float(body["section_mm2"]),
                material=str(body.get("material", "cobre")),
                three_phase=bool(body.get("three_phase", True)),
                power_factor=float(body.get("power_factor", 0.92)),
            )
        if tool == "convert":
            return convert_units(
                kind=str(body["kind"]),
                value=float(body["value"]),
            )
        raise ValueError(f"Calculadora desconhecida '{tool}'.")


class VoltFlowWebServer(ThreadingHTTPServer):
    """HTTPServer carregando o repositório compartilhado e o roteador VoltFlowWebApp."""

    def __init__(
        self,
        server_address: tuple[str, int],
        repo: FlowRepository,
    ) -> None:
        self.repo = repo
        self.app = VoltFlowWebApp(repo)
        super().__init__(server_address, VoltFlowRequestHandler)


class VoltFlowRequestHandler(BaseHTTPRequestHandler):
    """Adaptador HTTP fino delegando ao VoltFlowWebApp."""

    server: VoltFlowWebServer

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _dispatch(self, method: str) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length) if length > 0 else b""
        status, content_type, data = self.server.app.handle(method, self.path, raw_body)
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")


def create_server(
    host: str = "127.0.0.1",
    port: int = 8765,
    db_path: str | Path | None = None,
) -> VoltFlowWebServer:
    """Cria instância configurada do servidor VoltFlow."""
    repo = FlowRepository(db_path=db_path)
    return VoltFlowWebServer((host, port), repo)


def run_web_server(
    host: str = "127.0.0.1",
    port: int = 8765,
    db_path: str | Path | None = None,
    open_browser: bool = True,
) -> None:
    """Sobe o servidor web local e bloqueia até Ctrl+C."""
    server = create_server(host=host, port=port, db_path=db_path)
    actual_port = server.server_address[1]
    url = f"http://{host}:{actual_port}"
    print(f"VoltFlow Workbench ativo em {url} (Ctrl+C para encerrar)")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando VoltFlow Workbench...")
    finally:
        server.shutdown()
        server.server_close()
        server.repo.close()
