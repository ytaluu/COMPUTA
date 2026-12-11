"""Calculadoras rápidas de Engenharia Elétrica para uso in-flow sem troca de contexto."""

from __future__ import annotations

import math
from typing import Any

STANDARD_SECTIONS_MM2: tuple[float, ...] = (
    1.5, 2.5, 4.0, 6.0, 10.0, 16.0, 25.0, 35.0,
    50.0, 70.0, 95.0, 120.0, 150.0, 185.0, 240.0,
)

# Resistividade aproximada a ~70 C (regime de operação típico em baixa tensão) em Ohm*mm^2/m
RESISTIVITY_70C: dict[str, float] = {
    "cobre": 0.0217,
    "aluminio": 0.0360,
}


def _ensure_positive(value: float, name: str) -> float:
    if value <= 0:
        raise ValueError(f"'{name}' deve ser maior que zero (recebido: {value}).")
    return float(value)


def calc_ohm(
    voltage: float | None = None,
    current: float | None = None,
    resistance: float | None = None,
) -> dict[str, Any]:
    """Calcula a grandeza faltante pela Lei de Ohm e a potência dissipada (P = V * I)."""
    provided = sum(x is not None for x in (voltage, current, resistance))
    if provided != 2:
        raise ValueError("Informe exatamente 2 grandezas entre tensão (V), corrente (I) e resistência (R).")

    if voltage is None:
        i = _ensure_positive(float(current), "current")
        r = _ensure_positive(float(resistance), "resistance")
        v = i * r
    elif current is None:
        v = _ensure_positive(float(voltage), "voltage")
        r = _ensure_positive(float(resistance), "resistance")
        i = v / r
    else:
        v = _ensure_positive(float(voltage), "voltage")
        i = _ensure_positive(float(current), "current")
        r = v / i

    p = v * i
    return {
        "voltage_v": round(v, 4),
        "current_a": round(i, 4),
        "resistance_ohm": round(r, 4),
        "power_w": round(p, 4),
        "summary": f"V={v:.3g} V | I={i:.3g} A | R={r:.3g} Ω | P={p:.3g} W",
    }


def calc_ac_power(
    voltage: float,
    current: float,
    power_factor: float = 1.0,
    three_phase: bool = False,
) -> dict[str, Any]:
    """Calcula potência aparente (S), ativa (P) e reativa (Q) em CA monofásica ou trifásica."""
    v = _ensure_positive(voltage, "voltage")
    i = _ensure_positive(current, "current")
    if not 0.0 < power_factor <= 1.0:
        raise ValueError("Fator de potência deve estar entre 0 (exclusivo) e 1.0.")

    factor = math.sqrt(3.0) if three_phase else 1.0
    s_va = factor * v * i
    p_w = s_va * power_factor
    sin_phi = math.sqrt(max(0.0, 1.0 - power_factor ** 2))
    q_var = s_va * sin_phi
    phi_deg = math.degrees(math.acos(power_factor))
    system_label = "Trifásico" if three_phase else "Monofásico"

    return {
        "system": system_label,
        "apparent_va": round(s_va, 2),
        "active_w": round(p_w, 2),
        "reactive_var": round(q_var, 2),
        "power_factor": round(power_factor, 4),
        "phase_angle_deg": round(phi_deg, 2),
        "summary": (
            f"{system_label}: S={s_va/1000:.2f} kVA | P={p_w/1000:.2f} kW | "
            f"Q={q_var/1000:.2f} kVAr | φ={phi_deg:.1f}°"
        ),
    }


def calc_pfc_capacitor(
    active_power_kw: float,
    pf_initial: float,
    pf_target: float,
    voltage_v: float,
    freq_hz: float = 60.0,
    three_phase: bool = True,
) -> dict[str, Any]:
    """Dimensiona banco de capacitores (kVAr e uF) para correção de fator de potência."""
    p_kw = _ensure_positive(active_power_kw, "active_power_kw")
    v = _ensure_positive(voltage_v, "voltage_v")
    f = _ensure_positive(freq_hz, "freq_hz")

    if not (0.1 <= pf_initial < pf_target <= 1.0):
        raise ValueError("Verifique: 0.1 <= fp_inicial < fp_desejado <= 1.0.")

    phi1 = math.acos(pf_initial)
    phi2 = math.acos(pf_target)
    qc_kvar = p_kw * (math.tan(phi1) - math.tan(phi2))
    qc_var = qc_kvar * 1000.0
    omega = 2.0 * math.pi * f

    if three_phase:
        c_delta_uf = ((qc_var / 3.0) / (omega * (v ** 2))) * 1e6
        c_star_uf = (qc_var / (omega * (v ** 2))) * 1e6
        cap_desc = f"C_Δ={c_delta_uf:.1f} µF/fase | C_Y={c_star_uf:.1f} µF/fase"
        extra = {
            "c_delta_per_phase_uf": round(c_delta_uf, 2),
            "c_star_per_phase_uf": round(c_star_uf, 2),
        }
    else:
        c_uf = (qc_var / (omega * (v ** 2))) * 1e6
        cap_desc = f"C={c_uf:.1f} µF"
        extra = {"c_uf": round(c_uf, 2)}

    return {
        "qc_kvar": round(qc_kvar, 3),
        "pf_initial": pf_initial,
        "pf_target": pf_target,
        "voltage_v": v,
        "freq_hz": f,
        "three_phase": three_phase,
        **extra,
        "summary": f"Banco necessário: Qc={qc_kvar:.2f} kVAr @ {v:.0f} V / {f:.0f} Hz ({cap_desc})",
    }


def calc_voltage_divider(
    vin: float,
    r1_ohm: float,
    r2_ohm: float,
    r_load_ohm: float | None = None,
) -> dict[str, Any]:
    """Calcula divisor de tensão resistivo (com ou sem carga paralela em R2)."""
    v_in = _ensure_positive(vin, "vin")
    r1 = _ensure_positive(r1_ohm, "r1_ohm")
    r2 = _ensure_positive(r2_ohm, "r2_ohm")

    if r_load_ohm is not None:
        rl = _ensure_positive(r_load_ohm, "r_load_ohm")
        r2_eff = (r2 * rl) / (r2 + rl)
    else:
        r2_eff = r2

    v_out = v_in * (r2_eff / (r1 + r2_eff))
    i_total = v_in / (r1 + r2_eff)
    p_r1 = (i_total ** 2) * r1
    p_r2 = (v_out ** 2) / r2

    return {
        "vin_v": round(v_in, 4),
        "vout_v": round(v_out, 4),
        "ratio": round(v_out / v_in, 5),
        "i_divider_ma": round(i_total * 1000.0, 3),
        "p_r1_mw": round(p_r1 * 1000.0, 3),
        "p_r2_mw": round(p_r2 * 1000.0, 3),
        "r2_effective_ohm": round(r2_eff, 3),
        "summary": (
            f"Vout={v_out:.3f} V ({(v_out/v_in)*100:.1f}% de {v_in:g} V) | "
            f"I={i_total*1000:.2f} mA | P_R1={p_r1*1000:.1f} mW | P_R2={p_r2*1000:.1f} mW"
        ),
    }


def calc_rc_rl(
    r_ohm: float,
    c_uf: float | None = None,
    l_mh: float | None = None,
) -> dict[str, Any]:
    """Calcula constante de tempo (RC ou L/R), frequência de corte e ressonância LC."""
    r = _ensure_positive(r_ohm, "r_ohm")
    if c_uf is None and l_mh is None:
        raise ValueError("Informe ao menos capacitância (µF) ou indutância (mH).")

    result: dict[str, Any] = {"r_ohm": r}
    parts: list[str] = []

    if c_uf is not None:
        c_f = _ensure_positive(c_uf, "c_uf") * 1e-6
        tau_rc = r * c_f
        fc_rc = 1.0 / (2.0 * math.pi * tau_rc)
        result["tau_rc_ms"] = round(tau_rc * 1000.0, 4)
        result["fc_rc_hz"] = round(fc_rc, 3)
        parts.append(f"τ_RC={tau_rc*1000:.3g} ms | fc_RC={fc_rc:.3g} Hz")

    if l_mh is not None:
        l_h = _ensure_positive(l_mh, "l_mh") * 1e-3
        tau_rl = l_h / r
        fc_rl = r / (2.0 * math.pi * l_h)
        result["tau_rl_ms"] = round(tau_rl * 1000.0, 4)
        result["fc_rl_hz"] = round(fc_rl, 3)
        parts.append(f"τ_RL={tau_rl*1000:.3g} ms | fc_RL={fc_rl:.3g} Hz")

    if c_uf is not None and l_mh is not None:
        c_f = float(c_uf) * 1e-6
        l_h = float(l_mh) * 1e-3
        f0 = 1.0 / (2.0 * math.pi * math.sqrt(l_h * c_f))
        q_series = (1.0 / r) * math.sqrt(l_h / c_f)
        result["f0_lc_hz"] = round(f0, 3)
        result["q_series"] = round(q_series, 3)
        parts.append(f"f0_LC={f0:.3g} Hz | Q={q_series:.2f}")

    result["summary"] = " | ".join(parts)
    return result


def calc_voltage_drop(
    current_a: float,
    length_m: float,
    voltage_v: float,
    section_mm2: float,
    material: str = "cobre",
    three_phase: bool = True,
    power_factor: float = 0.92,
) -> dict[str, Any]:
    """Calcula queda de tensão percentual (ΔV%) e sugere seção comercial mínima se acima de 4%."""
    i = _ensure_positive(current_a, "current_a")
    length = _ensure_positive(length_m, "length_m")
    v = _ensure_positive(voltage_v, "voltage_v")
    sec = _ensure_positive(section_mm2, "section_mm2")
    if not 0.1 <= power_factor <= 1.0:
        raise ValueError("Fator de potência deve estar entre 0.1 e 1.0.")

    mat_key = material.strip().lower()
    if mat_key not in RESISTIVITY_70C:
        raise ValueError(f"Material inválido '{material}'. Use 'cobre' ou 'aluminio'.")

    rho = RESISTIVITY_70C[mat_key]
    phase_factor = math.sqrt(3.0) if three_phase else 2.0

    dv_v = (phase_factor * rho * length * i * power_factor) / sec
    dv_pct = (dv_v / v) * 100.0

    suggested_mm2 = None
    for candidate in STANDARD_SECTIONS_MM2:
        cand_dv_pct = ((phase_factor * rho * length * i * power_factor) / candidate) / v * 100.0
        if cand_dv_pct <= 4.0:
            suggested_mm2 = candidate
            break

    status_ok = dv_pct <= 4.0
    return {
        "dv_volts": round(dv_v, 3),
        "dv_percent": round(dv_pct, 3),
        "within_4pct_limit": status_ok,
        "suggested_min_section_mm2": suggested_mm2,
        "material": mat_key,
        "section_mm2": sec,
        "summary": (
            f"ΔV={dv_v:.2f} V ({dv_pct:.2f}%) em {sec:g} mm² ({mat_key}) — "
            + ("OK (≤ 4%)" if status_ok else f"ACIMA DE 4% (sugerido ≥ {suggested_mm2} mm²)")
        ),
    }


def convert_units(kind: str, value: float) -> dict[str, Any]:
    """Conversões frequentes na Engenharia Elétrica."""
    k = kind.strip().lower()
    if k == "dbm_to_mw":
        mw = 10.0 ** (value / 10.0)
        return {"input": value, "output": round(mw, 6), "unit": "mW", "summary": f"{value:g} dBm = {mw:.4g} mW"}
    if k == "mw_to_dbm":
        mw = _ensure_positive(value, "value")
        dbm = 10.0 * math.log10(mw)
        return {"input": value, "output": round(dbm, 4), "unit": "dBm", "summary": f"{value:g} mW = {dbm:.3f} dBm"}
    if k == "awg_to_mm2":
        # Fórmula padrão ASTM B258 para AWG (-3 a 40)
        if value < -3 or value > 40:
            raise ValueError("AWG deve estar entre -3 (4/0) e 40.")
        d_mm = 0.127 * (92.0 ** ((36.0 - value) / 39.0))
        area = (math.pi / 4.0) * (d_mm ** 2)
        return {"input": value, "output": round(area, 4), "unit": "mm²", "summary": f"AWG {value:g} ≈ {area:.3f} mm²"}
    if k == "mm2_to_awg":
        area = _ensure_positive(value, "value")
        d_mm = math.sqrt((4.0 * area) / math.pi)
        awg = 36.0 - 39.0 * (math.log(d_mm / 0.127) / math.log(92.0))
        return {"input": value, "output": round(awg, 2), "unit": "AWG", "summary": f"{value:g} mm² ≈ AWG {awg:.1f}"}
    if k == "hz_to_rads":
        rads = 2.0 * math.pi * value
        return {"input": value, "output": round(rads, 4), "unit": "rad/s", "summary": f"{value:g} Hz = {rads:.3f} rad/s"}
    if k == "rads_to_hz":
        hz = value / (2.0 * math.pi)
        return {"input": value, "output": round(hz, 4), "unit": "Hz", "summary": f"{value:g} rad/s = {hz:.3f} Hz"}

    valid = "dbm_to_mw, mw_to_dbm, awg_to_mm2, mm2_to_awg, hz_to_rads, rads_to_hz"
    raise ValueError(f"Conversão desconhecida '{kind}'. Opções: {valid}")
