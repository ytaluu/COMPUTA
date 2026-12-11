"""Testes de persistência SQLite, exportação Markdown, áudio WAV, servidor Web e CLI."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from voltflow.audio.noise import generate_noise_wav_bytes
from voltflow.cli import main as cli_main
from voltflow.storage.exporter import export_session_markdown
from voltflow.storage.repository import FlowRepository
from voltflow.ui.web import VoltFlowWebApp


class StorageAudioWebCliTests(unittest.TestCase):
    def test_repository_lifecycle_and_markdown_export(self) -> None:
        repo = FlowRepository(":memory:")
        try:
            session = repo.start_session(
                title="Projetar filtro EMI",
                profile_key="esquematico",
                challenge=4,
                skill=4,
                clarity=5,
                premises="24Vdc, Imax=8A, cispr 25",
            )
            self.assertEqual(session.status, "active")

            with self.assertRaises(ValueError):
                repo.start_session(title="Outra", profile_key="calculo")

            park = repo.add_parking_item("Checar indutor modo comum", category="datasheet")
            self.assertFalse(park.resolved)
            toggled = repo.toggle_parking_resolved(park.id)  # type: ignore[arg-type]
            self.assertTrue(toggled.resolved)

            repo.add_bench_note("Ressonância medida em 180 kHz")
            repo.log_interruption("falta_datasheet", note="Curva B82725")
            repo.log_calculation("rc_rl", "fc_RC=159 Hz", {"r": 1000}, {"fc": 159})

            done = repo.stop_session(
                where_stopped="Esquemático folha 2",
                next_step="Simular atenuação em 1 MHz",
                flow_rating=5,
                focused_seconds_override=2400,
            )
            self.assertEqual(done.status, "completed")
            self.assertEqual(done.focused_seconds, 2400)

            last = repo.get_last_completed_session()
            self.assertIsNotNone(last)
            self.assertEqual(last.next_step, "Simular atenuação em 1 MHz")  # type: ignore[union-attr]

            md = export_session_markdown(
                session=done,
                notes=repo.list_bench_notes(done.id),  # type: ignore[arg-type]
                calculations=repo.list_calculations(session_id=done.id),
                parking_items=repo.list_parking_items(),
                interruptions=repo.list_interruptions(session_id=done.id),
            )
            self.assertIn("Diário Técnico VoltFlow — Projetar filtro EMI", md)
            self.assertIn("Ressonância medida em 180 kHz", md)
            self.assertIn("fc_RC=159 Hz", md)
            self.assertIn("Simular atenuação em 1 MHz", md)
        finally:
            repo.close()

    def test_procedural_wav_generation(self) -> None:
        brown = generate_noise_wav_bytes(kind="brown", duration_sec=0.5, sample_rate=8000)
        pink = generate_noise_wav_bytes(kind="pink", duration_sec=0.5, sample_rate=8000)
        self.assertTrue(brown.startswith(b"RIFF"))
        self.assertIn(b"WAVE", brown[:16])
        self.assertTrue(pink.startswith(b"RIFF"))
        self.assertGreater(len(brown), 8000)

    def test_web_app_api_end_to_end(self) -> None:
        repo = FlowRepository(":memory:")
        app = VoltFlowWebApp(repo)
        try:
            status, ctype, raw_html = app.handle("GET", "/")
            self.assertEqual(status, 200)
            self.assertIn("text/html", ctype)
            self.assertIn("VoltFlow Workbench", raw_html.decode("utf-8"))

            def post_json(path: str, payload: dict) -> tuple[int, dict]:
                st, _ct, data = app.handle("POST", path, json.dumps(payload).encode("utf-8"))
                return st, json.loads(data.decode("utf-8"))

            st, started = post_json(
                "/api/session/start",
                {"title": "Correção FP QGBT", "profile_key": "calculo", "challenge": 4, "skill": 4, "clarity": 5},
            )
            self.assertEqual(st, 201)
            sid = started["session"]["id"]

            st, pfc = post_json(
                "/api/calc/pfc",
                {"active_power_kw": 80, "pf_initial": 0.78, "pf_target": 0.95, "voltage_v": 380},
            )
            self.assertEqual(st, 200)
            self.assertIn("qc_kvar", pfc)

            st, _ = post_json("/api/parking", {"content": "Cotar contator capacitivo", "category": "compra"})
            self.assertEqual(st, 201)
            st, _ = post_json("/api/note", {"content": "Banco 30 kVAr atende com folga"})
            self.assertEqual(st, 201)
            st, _ = post_json("/api/interruption", {"kind": "comunicacao", "note": "Alinhamento cliente"})
            self.assertEqual(st, 201)
            st, _ = post_json(
                "/api/session/stop",
                {"where_stopped": "Memorial seção 3", "next_step": "Selecionar disjuntor", "flow_rating": 4, "focused_seconds_override": 1800},
            )
            self.assertEqual(st, 200)

            st, _ct, raw_state = app.handle("GET", "/api/state")
            self.assertEqual(st, 200)
            state = json.loads(raw_state.decode("utf-8"))
            self.assertIsNone(state["active_session"])
            self.assertEqual(state["telemetry"]["total_sessions"], 1)
            self.assertEqual(len(state["calculations"]), 1)

            st, _ct, raw_md = app.handle("GET", f"/api/session/{sid}/export")
            self.assertEqual(st, 200)
            self.assertIn("Correção FP QGBT", raw_md.decode("utf-8"))

            st, ctype, wav_data = app.handle("GET", "/api/audio/brown.wav")
            self.assertEqual(st, 200)
            self.assertEqual(ctype, "audio/wav")
            self.assertTrue(wav_data.startswith(b"RIFF"))
        finally:
            repo.close()

    def test_cli_workflow_with_temp_db(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db = str(Path(tmpdir) / "cli_test.db")
            self.assertEqual(cli_main(["--db", db, "profiles"]), 0)
            self.assertEqual(
                cli_main(["--db", db, "start", "Ensaio fonte 24V", "--profile", "bancada"]),
                0,
            )
            self.assertEqual(
                cli_main(["--db", db, "calc", "ohm", "--voltage", "24", "--current", "2"]),
                0,
            )
            self.assertEqual(cli_main(["--db", db, "park", "Comprar ponta x10"]), 0)
            self.assertEqual(cli_main(["--db", db, "note", "Ripple 18 mVpp"]), 0)
            self.assertEqual(
                cli_main(["--db", db, "stop", "--where", "Teste carga", "--next", "Ensaio térmico", "--seconds", "900"]),
                0,
            )
            self.assertEqual(cli_main(["--db", db, "stats"]), 0)
            out_md = Path(tmpdir) / "diario.md"
            self.assertEqual(cli_main(["--db", db, "export", "--out", str(out_md)]), 0)
            self.assertTrue(out_md.exists())
            self.assertIn("Ensaio fonte 24V", out_md.read_text(encoding="utf-8"))



class StandaloneHooksTests(unittest.TestCase):
    def test_ping_and_hud_open_hook(self) -> None:
        repo = FlowRepository(":memory:")
        app = VoltFlowWebApp(repo)
        try:
            st, _ct, raw = app.handle("GET", "/api/ping")
            self.assertEqual(st, 200)
            self.assertEqual(json.loads(raw)["app"], "voltflow")

            st, _ct, _raw = app.handle("POST", "/api/hud/open", b"")
            self.assertEqual(st, 501)  # sem gancho (modo web normal)

            calls: list[int] = []
            app.hud_opener = lambda: (calls.append(1), True)[1]
            st, _ct, raw = app.handle("POST", "/api/hud/open", b"")
            self.assertEqual(st, 200)
            self.assertTrue(json.loads(raw)["opened"])
            self.assertEqual(calls, [1])
        finally:
            repo.close()


if __name__ == "__main__":
    unittest.main()
