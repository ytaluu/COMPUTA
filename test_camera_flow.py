"""Testes do módulo de câmera opcional, índice híbrido e integração API/SQLite."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from voltflow.cli import main as cli_main
from voltflow.storage.exporter import export_session_markdown
from voltflow.storage.repository import FlowRepository
from voltflow.ui.web import VoltFlowWebApp
from voltflow.vision.camera_flow import (
    CameraSample,
    classify_camera_state,
    summarize_camera_samples,
)


class CameraFlowTests(unittest.TestCase):
    def test_classify_and_summarize_camera_samples(self) -> None:
        self.assertEqual(classify_camera_state(False, 0.9, 0.1, 0.1), "ausente")
        self.assertEqual(classify_camera_state(True, 0.8, 0.1, 0.7), "fadiga_visual")
        self.assertEqual(classify_camera_state(True, 0.85, 0.2, 0.15), "foco_estavel")
        self.assertEqual(classify_camera_state(True, 0.4, 0.7, 0.1), "agitacao_distracao")

        samples = [
            CameraSample(None, 1, True, 0.88, 0.12, 0.10, "foco_estavel"),
            CameraSample(None, 1, True, 0.92, 0.08, 0.15, "foco_estavel"),
            CameraSample(None, 1, True, 0.82, 0.18, 0.20, "foco_estavel"),
        ]
        summary = summarize_camera_samples(samples, interruption_count=0, flow_rating=5)
        self.assertEqual(summary["sample_count"], 3)
        self.assertEqual(summary["presence_pct"], 100.0)
        self.assertEqual(summary["dominant_state"], "foco_estavel")
        self.assertGreater(summary["hybrid_flow_score"], 80.0)

    def test_camera_persistence_web_api_and_markdown_export(self) -> None:
        repo = FlowRepository(":memory:")
        app = VoltFlowWebApp(repo)
        try:
            st, start_res = (lambda r: (r[0], json.loads(r[2].decode("utf-8"))))(
                app.handle(
                    "POST",
                    "/api/session/start",
                    json.dumps({"title": "Análise harmônica", "profile_key": "simulacao"}).encode("utf-8"),
                )
            )
            self.assertEqual(st, 201)
            sid = start_res["session"]["id"]

            st, _ct, raw_cam = app.handle(
                "POST",
                "/api/camera/sample",
                json.dumps(
                    {
                        "face_detected": True,
                        "attention_score": 0.9,
                        "motion_score": 0.15,
                        "fatigue_score": 0.1,
                    }
                ).encode("utf-8"),
            )
            self.assertEqual(st, 201)
            cam_payload = json.loads(raw_cam.decode("utf-8"))
            self.assertEqual(cam_payload["sample"]["state_label"], "foco_estavel")
            self.assertEqual(cam_payload["summary"]["sample_count"], 1)

            app.handle(
                "POST",
                "/api/session/stop",
                json.dumps({"where_stopped": "FFT", "flow_rating": 5, "focused_seconds_override": 1200}).encode("utf-8"),
            )

            st, _ct, raw_md = app.handle("GET", f"/api/session/{sid}/export")
            self.assertEqual(st, 200)
            md = raw_md.decode("utf-8")
            self.assertIn("Sinais da Câmera (Local / Opcional)", md)
            self.assertIn("Índice Híbrido de Flow", md)

            st, _ct, raw_state = app.handle("GET", "/api/state")
            self.assertEqual(st, 200)
            state = json.loads(raw_state.decode("utf-8"))
            telemetry = state["telemetry"]
            self.assertEqual(len(telemetry["camera_timeline"]), 1)
            self.assertIsNotNone(telemetry["avg_hybrid_flow_score"])
            pt = telemetry["scatter_points"][0]
            self.assertTrue(pt["has_camera_data"])
            self.assertIsNotNone(pt["composed_skill"])
            self.assertIsNotNone(pt["hybrid_flow_score"])
        finally:
            repo.close()

    def test_cli_camera_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db = str(Path(tmpdir) / "cam.db")
            self.assertEqual(cli_main(["--db", db, "camera"]), 0)


if __name__ == "__main__":
    unittest.main()
