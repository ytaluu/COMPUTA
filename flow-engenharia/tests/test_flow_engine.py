"""Testes do motor de flow, perfis elétricos e telemetria."""

from __future__ import annotations

import unittest

from voltflow.core.analytics import build_telemetry_summary
from voltflow.core.flow_engine import classify_quadrant, compute_break_plan, evaluate_entry
from voltflow.core.models import FlowQuadrant, FlowSession, InterruptionEvent
from voltflow.core.profiles import get_profile, list_profiles


class FlowEngineTests(unittest.TestCase):
    def test_profiles_and_checklists(self) -> None:
        profiles = list_profiles()
        self.assertGreaterEqual(len(profiles), 5)
        for prof in profiles:
            self.assertGreater(len(prof.preflight_checklist), 0)
            self.assertEqual(get_profile(prof.key), prof)
        with self.assertRaises(ValueError):
            get_profile("inexistente")

    def test_quadrant_classification_covers_grid(self) -> None:
        self.assertEqual(classify_quadrant(4, 4), FlowQuadrant.FLOW)
        self.assertEqual(classify_quadrant(5, 4), FlowQuadrant.FLOW)
        self.assertEqual(classify_quadrant(5, 2), FlowQuadrant.ANXIETY)
        self.assertEqual(classify_quadrant(2, 5), FlowQuadrant.BOREDOM)
        self.assertEqual(classify_quadrant(1, 2), FlowQuadrant.APATHY)
        with self.assertRaises(ValueError):
            classify_quadrant(0, 3)

    def test_entry_guidance_low_clarity_recommends_scoping(self) -> None:
        guidance = evaluate_entry(challenge=4, skill=4, clarity=2, profile_key="esquematico")
        self.assertTrue(guidance.should_scope_first)
        self.assertEqual(guidance.recommended_warmup_min, 10)

        ideal = evaluate_entry(challenge=4, skill=4, clarity=5, profile_key="calculo")
        self.assertFalse(ideal.should_scope_first)
        self.assertEqual(ideal.quadrant, FlowQuadrant.FLOW)

    def test_break_plan_proportional_and_eye_rest(self) -> None:
        short = compute_break_plan(120, "calculo")
        self.assertEqual(short["recommended_break_seconds"], 60)
        self.assertFalse(short["eye_rest_recommended"])

        long_cad = compute_break_plan(3000, "esquematico")  # 50 min > 45 min threshold
        self.assertEqual(long_cad["recommended_break_seconds"], 660)
        self.assertTrue(long_cad["eye_rest_recommended"])

    def test_telemetry_summary(self) -> None:
        sessions = [
            FlowSession(
                id=1,
                title="Roteamento fonte chaveada",
                profile_key="esquematico",
                started_at="2026-12-09T10:00:00+00:00",
                ended_at="2026-12-09T10:50:00+00:00",
                focused_seconds=3000,
                recommended_break_seconds=660,
                challenge=4,
                skill=4,
                clarity=5,
                flow_rating=5,
                quadrant="flow",
                status="completed",
            ),
            FlowSession(
                id=2,
                title="Dimensionar banco capacitores",
                profile_key="calculo",
                started_at="2026-12-09T14:00:00+00:00",
                ended_at="2026-12-09T14:30:00+00:00",
                focused_seconds=1800,
                recommended_break_seconds=360,
                challenge=5,
                skill=2,
                clarity=3,
                flow_rating=3,
                quadrant="anxiety",
                status="completed",
            ),
        ]
        interruptions = [
            InterruptionEvent(id=1, session_id=2, kind="falta_datasheet", note="Capacitor EPCOS")
        ]
        summary = build_telemetry_summary(sessions, interruptions)
        self.assertEqual(summary["total_sessions"], 2)
        self.assertEqual(summary["total_focused_minutes"], 80.0)
        self.assertEqual(summary["flow_rate_pct"], 50.0)
        self.assertEqual(summary["avg_flow_rating"], 4.0)
        self.assertEqual(summary["interruptions_by_kind"][0]["kind"], "falta_datasheet")


if __name__ == "__main__":
    unittest.main()
