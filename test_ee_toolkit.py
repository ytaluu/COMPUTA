"""Testes da bancada de cálculos de Engenharia Elétrica (ee_toolkit)."""

from __future__ import annotations

import math
import unittest

from voltflow.ee_toolkit.calculators import (
    calc_ac_power,
    calc_ohm,
    calc_pfc_capacitor,
    calc_rc_rl,
    calc_voltage_divider,
    calc_voltage_drop,
    convert_units,
)


class EEToolkitTests(unittest.TestCase):
    def test_ohm_law_variants(self) -> None:
        res_v = calc_ohm(current=2.0, resistance=12.0)
        self.assertAlmostEqual(res_v["voltage_v"], 24.0)
        self.assertAlmostEqual(res_v["power_w"], 48.0)

        res_i = calc_ohm(voltage=12.0, resistance=4.0)
        self.assertAlmostEqual(res_i["current_a"], 3.0)

        res_r = calc_ohm(voltage=5.0, current=0.5)
        self.assertAlmostEqual(res_r["resistance_ohm"], 10.0)

        with self.assertRaises(ValueError):
            calc_ohm(voltage=12.0)

    def test_ac_power_single_and_three_phase(self) -> None:
        single = calc_ac_power(220.0, 10.0, power_factor=0.8, three_phase=False)
        self.assertAlmostEqual(single["apparent_va"], 2200.0)
        self.assertAlmostEqual(single["active_w"], 1760.0)
        self.assertAlmostEqual(single["reactive_var"], 1320.0)

        three = calc_ac_power(380.0, 100.0, power_factor=0.9, three_phase=True)
        expected_s = math.sqrt(3.0) * 380.0 * 100.0
        self.assertAlmostEqual(three["apparent_va"], round(expected_s, 2))
        self.assertAlmostEqual(three["active_w"], round(expected_s * 0.9, 2))

    def test_pfc_capacitor_bank(self) -> None:
        res = calc_pfc_capacitor(
            active_power_kw=100.0,
            pf_initial=0.75,
            pf_target=0.95,
            voltage_v=380.0,
            freq_hz=60.0,
            three_phase=True,
        )
        expected_qc = 100.0 * (math.tan(math.acos(0.75)) - math.tan(math.acos(0.95)))
        self.assertAlmostEqual(res["qc_kvar"], round(expected_qc, 3))
        self.assertGreater(res["c_delta_per_phase_uf"], 0.0)
        self.assertAlmostEqual(res["c_star_per_phase_uf"], round(res["c_delta_per_phase_uf"] * 3, 1), delta=0.2)

    def test_voltage_divider_with_and_without_load(self) -> None:
        unloaded = calc_voltage_divider(12.0, 1000.0, 1000.0)
        self.assertAlmostEqual(unloaded["vout_v"], 6.0)

        loaded = calc_voltage_divider(12.0, 1000.0, 1000.0, r_load_ohm=1000.0)
        self.assertAlmostEqual(loaded["vout_v"], 4.0)

    def test_rc_rl_lc_resonance(self) -> None:
        rc = calc_rc_rl(r_ohm=1000.0, c_uf=1.0)
        self.assertAlmostEqual(rc["tau_rc_ms"], 1.0)
        self.assertAlmostEqual(rc["fc_rc_hz"], round(1.0 / (2 * math.pi * 1e-3), 3))

        rlc = calc_rc_rl(r_ohm=10.0, c_uf=10.0, l_mh=10.0)
        self.assertIn("f0_lc_hz", rlc)
        self.assertGreater(rlc["q_series"], 0.0)

    def test_voltage_drop_and_section_suggestion(self) -> None:
        bad = calc_voltage_drop(
            current_a=60.0,
            length_m=120.0,
            voltage_v=220.0,
            section_mm2=4.0,
            material="cobre",
            three_phase=True,
        )
        self.assertFalse(bad["within_4pct_limit"])
        self.assertIsNotNone(bad["suggested_min_section_mm2"])
        self.assertGreater(bad["suggested_min_section_mm2"], 4.0)

    def test_unit_conversions(self) -> None:
        self.assertAlmostEqual(convert_units("dbm_to_mw", 20.0)["output"], 100.0)
        self.assertAlmostEqual(convert_units("mw_to_dbm", 100.0)["output"], 20.0)
        self.assertAlmostEqual(convert_units("hz_to_rads", 60.0)["output"], round(120 * math.pi, 4))
        awg14 = convert_units("awg_to_mm2", 14.0)["output"]
        self.assertAlmostEqual(awg14, 2.08, delta=0.05)


if __name__ == "__main__":
    unittest.main()
