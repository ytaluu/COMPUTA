"""Interface de linha de comando (CLI) do VoltFlow."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from voltflow.core.analytics import build_telemetry_summary
from voltflow.core.flow_engine import compute_break_plan, elapsed_seconds_since, evaluate_entry
from voltflow.core.models import INTERRUPTION_LABELS
from voltflow.core.profiles import get_profile, list_profiles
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
from voltflow.ui.web import run_web_server
from voltflow.vision.camera_flow import (
    is_opencv_available,
    run_opencv_camera_probe,
    summarize_camera_samples,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="voltflow",
        description="VoltFlow — Workbench Python para Estado de Flow na Engenharia Elétrica",
    )
    parser.add_argument(
        "--db",
        default=None,
        help="Caminho alternativo para o banco SQLite (padrão: ~/.voltflow/voltflow.db)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("profiles", help="Lista os perfis de atividade elétrica e checklists")

    p_start = sub.add_parser("start", help="Inicia uma sessão Flowmodoro")
    p_start.add_argument("title", help="Foco único da sessão")
    p_start.add_argument("--profile", default="calculo", help="Chave do perfil elétrico")
    p_start.add_argument("--challenge", type=int, default=3, help="Desafio percebido (1-5)")
    p_start.add_argument("--skill", type=int, default=3, help="Habilidade/domínio (1-5)")
    p_start.add_argument("--clarity", type=int, default=4, help="Clareza técnica inicial (1-5)")
    p_start.add_argument("--premises", default="", help="Premissas ativas (ex.: 380V, Ib=80A, NBR 5410)")

    sub.add_parser("status", help="Exibe sessão ativa ou último snapshot de retomada")

    p_stop = sub.add_parser("stop", help="Encerra sessão ativa salvando snapshot mental")
    p_stop.add_argument("--where", default="", help="Onde parei")
    p_stop.add_argument("--next", dest="next_step", default="", help="Próximo passo exato")
    p_stop.add_argument("--blocker", default="", help="Bloqueio atual")
    p_stop.add_argument("--flow-rating", type=int, default=None, help="Avaliação de flow (1-5)")
    p_stop.add_argument("--seconds", type=int, default=None, help="Sobrescrever duração em segundos")

    p_park = sub.add_parser("park", help="Captura item no Parking Lot sem perder foco")
    p_park.add_argument("content", help="Descrição da pendência/distração")
    p_park.add_argument("--category", default="pendencia", help="Categoria (pendencia, datasheet, compra)")

    p_parking = sub.add_parser("parking", help="Lista itens do Parking Lot")
    p_parking.add_argument("--pending", action="store_true", help="Mostrar apenas pendentes")

    p_note = sub.add_parser("note", help="Adiciona anotação de bancada à sessão ativa")
    p_note.add_argument("content", help="Texto da anotação ou medição")

    p_int = sub.add_parser("interrupt", help="Registra interrupção na sessão ativa")
    p_int.add_argument("kind", choices=sorted(INTERRUPTION_LABELS.keys()), help="Tipo de quebra")
    p_int.add_argument("--note", default="", help="Observação opcional")

    # Calculadoras in-flow
    p_calc = sub.add_parser("calc", help="Calculadoras elétricas in-flow")
    calc_sub = p_calc.add_subparsers(dest="calc_tool", required=True)

    c_ohm = calc_sub.add_parser("ohm", help="Lei de Ohm (informe 2 de V, I, R)")
    c_ohm.add_argument("--voltage", type=float, default=None)
    c_ohm.add_argument("--current", type=float, default=None)
    c_ohm.add_argument("--resistance", type=float, default=None)

    c_pow = calc_sub.add_parser("power", help="Potência CA monofásica ou trifásica")
    c_pow.add_argument("--voltage", type=float, required=True)
    c_pow.add_argument("--current", type=float, required=True)
    c_pow.add_argument("--pf", type=float, default=1.0)
    c_pow.add_argument("--three-phase", action="store_true")

    c_pfc = calc_sub.add_parser("pfc", help="Dimensionamento de banco de capacitores")
    c_pfc.add_argument("--kw", type=float, required=True)
    c_pfc.add_argument("--pf-initial", type=float, required=True)
    c_pfc.add_argument("--pf-target", type=float, required=True)
    c_pfc.add_argument("--voltage", type=float, required=True)
    c_pfc.add_argument("--freq", type=float, default=60.0)
    c_pfc.add_argument("--single-phase", action="store_true")

    c_div = calc_sub.add_parser("divider", help="Divisor de tensão resistivo")
    c_div.add_argument("--vin", type=float, required=True)
    c_div.add_argument("--r1", type=float, required=True)
    c_div.add_argument("--r2", type=float, required=True)
    c_div.add_argument("--rload", type=float, default=None)

    c_rc = calc_sub.add_parser("rc", help="Constante de tempo e corte RC/RL/LC")
    c_rc.add_argument("--r", type=float, required=True)
    c_rc.add_argument("--c-uf", type=float, default=None)
    c_rc.add_argument("--l-mh", type=float, default=None)

    c_drop = calc_sub.add_parser("drop", help="Queda de tensão percentual (ΔV)")
    c_drop.add_argument("--current", type=float, required=True)
    c_drop.add_argument("--length", type=float, required=True)
    c_drop.add_argument("--voltage", type=float, required=True)
    c_drop.add_argument("--section", type=float, required=True)
    c_drop.add_argument("--material", default="cobre", choices=["cobre", "aluminio"])
    c_drop.add_argument("--single-phase", action="store_true")
    c_drop.add_argument("--pf", type=float, default=0.92)

    c_conv = calc_sub.add_parser("convert", help="Conversões rápidas de unidades")
    c_conv.add_argument("kind", choices=["dbm_to_mw", "mw_to_dbm", "awg_to_mm2", "mm2_to_awg", "hz_to_rads", "rads_to_hz"])
    c_conv.add_argument("value", type=float)

    sub.add_parser("stats", help="Exibe telemetria de flow e recomendações")

    p_exp = sub.add_parser("export", help="Exporta diário técnico de uma sessão em Markdown")
    p_exp.add_argument("session_id", type=int, nargs="?", default=None)
    p_exp.add_argument("--out", default=None, help="Arquivo .md de destino")

    p_web = sub.add_parser("web", help="Inicia o Web Workbench local em Python")
    p_web.add_argument("--host", default="127.0.0.1")
    p_web.add_argument("--port", type=int, default=8765)
    p_web.add_argument("--no-browser", action="store_true")

    sub.add_parser("hud", help="Abre a janela flutuante Mini-HUD em Tkinter")

    p_cam = sub.add_parser("camera", help="Verifica sensor de câmera opcional e exibe telemetria visual")
    p_cam.add_argument("--probe", type=int, default=0, help="Captura N segundos via OpenCV (se instalado)")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "web":
        run_web_server(
            host=args.host,
            port=args.port,
            db_path=args.db,
            open_browser=not args.no_browser,
        )
        return 0

    if args.command == "hud":
        from voltflow.ui.hud import launch_hud

        launch_hud(db_path=args.db)
        return 0

    repo = FlowRepository(db_path=args.db)
    try:
        return _dispatch_command(args, repo)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    finally:
        repo.close()


def _dispatch_command(args: argparse.Namespace, repo: FlowRepository) -> int:
    if args.command == "profiles":
        for p in list_profiles():
            print(f"[{p.key}] {p.name} — {p.description}")
            for item in p.preflight_checklist:
                print(f"   - {item}")
        return 0

    if args.command == "start":
        guidance = evaluate_entry(args.challenge, args.skill, args.clarity, args.profile)
        session = repo.start_session(
            title=args.title,
            profile_key=args.profile,
            challenge=args.challenge,
            skill=args.skill,
            clarity=args.clarity,
            premises=args.premises,
        )
        prof = get_profile(session.profile_key)
        print(f"Sessão #{session.id} iniciada [{prof.name}]: {session.title}")
        print(f"Quadrante: {guidance.quadrant.value} | Orientação: {guidance.message}")
        return 0

    if args.command == "status":
        active = repo.get_active_session()
        if active:
            sec = elapsed_seconds_since(active.started_at)
            plan = compute_break_plan(sec, active.profile_key)
            print(f"Sessão ativa #{active.id}: {active.title} [{active.profile_key}]")
            print(f"Tempo em imersão: {round(sec/60, 1)} min | Pausa sugerida: {plan['recommended_break_minutes']} min")
            if active.premises:
                print(f"Premissas: {active.premises}")
            return 0
        last = repo.get_last_completed_session()
        if last:
            print(f"Nenhuma sessão ativa. Último snapshot (#{last.id} — {last.title}):")
            print(f"  Onde parei: {last.where_stopped or '—'}")
            print(f"  Próximo passo: {last.next_step or '—'}")
            if last.premises:
                print(f"  Premissas: {last.premises}")
        else:
            print("Nenhuma sessão registrada ainda.")
        return 0

    if args.command == "stop":
        session = repo.stop_session(
            where_stopped=args.where,
            next_step=args.next_step,
            blocker=args.blocker,
            flow_rating=args.flow_rating,
            focused_seconds_override=args.seconds,
        )
        plan = compute_break_plan(session.focused_seconds, session.profile_key)
        print(f"Sessão #{session.id} concluída: {round(session.focused_seconds/60, 1)} min em imersão.")
        print(f"Pausa recomendada: {plan['recommended_break_minutes']} min | {plan['eye_rest_message']}")
        return 0

    if args.command == "park":
        item = repo.add_parking_item(args.content, category=args.category)
        print(f"Parking Lot #{item.id} [{item.category}]: {item.content}")
        return 0

    if args.command == "parking":
        items = repo.list_parking_items(include_resolved=not args.pending)
        if not items:
            print("Parking Lot vazio.")
        for item in items:
            mark = "x" if item.resolved else " "
            print(f"[{mark}] #{item.id} ({item.category}) {item.content}")
        return 0

    if args.command == "note":
        note = repo.add_bench_note(args.content)
        print(f"Nota #{note['id']} salva na sessão #{note['session_id']}.")
        return 0

    if args.command == "interrupt":
        ev = repo.log_interruption(args.kind, note=args.note)
        print(f"Interrupção #{ev.id} registrada ({INTERRUPTION_LABELS[ev.kind]}).")
        return 0

    if args.command == "calc":
        return _run_calc_cli(args, repo)

    if args.command == "stats":
        sessions = repo.list_sessions(limit=500)
        interruptions = repo.list_interruptions()
        cam_samples = repo.list_camera_samples(limit=500)
        summary = build_telemetry_summary(sessions, interruptions, camera_samples=cam_samples)
        print(
            f"Sessões: {summary['total_sessions']} | Total focado: {summary['total_focused_minutes']} min | "
            f"Taxa Flow: {summary['flow_rate_pct']}% | Pico: {summary['peak_hour'] or '—'}"
        )
        for tip in summary["recommendations"]:
            print(f"- {tip}")
        return 0

    if args.command == "export":
        sid = args.session_id
        session = repo.get_session(sid) if sid is not None else repo.get_last_completed_session()
        if session is None or session.id is None:
            print("Nenhuma sessão encontrada para exportar.")
            return 1
        cam_samples = repo.list_camera_samples(session_id=session.id, limit=500)
        md = export_session_markdown(
            session=session,
            notes=repo.list_bench_notes(session.id),
            calculations=repo.list_calculations(session_id=session.id, limit=200),
            parking_items=[p for p in repo.list_parking_items() if p.session_id == session.id],
            interruptions=repo.list_interruptions(session_id=session.id),
            camera_samples=cam_samples,
        )
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
            print(f"Diário exportado para {args.out}")
        else:
            print(md)
        return 0

    if args.command == "camera":
        if args.probe > 0:
            try:
                captured = run_opencv_camera_probe(duration_sec=args.probe)
                for s in captured:
                    repo.log_camera_sample(
                        face_detected=s.face_detected,
                        attention_score=s.attention_score,
                        motion_score=s.motion_score,
                        fatigue_score=s.fatigue_score,
                    )
                print(f"{len(captured)} amostras capturadas via OpenCV.")
            except RuntimeError as exc:
                print(f"Aviso: {exc}")
                return 1
        samples = repo.list_camera_samples(limit=200)
        summary = summarize_camera_samples(samples)
        print(f"OpenCV nativo disponível: {'Sim' if is_opencv_available() else 'Não (use a aba Câmera Flow no Web Workbench)'}")
        print(f"Amostras armazenadas: {summary['sample_count']} | Presença: {summary['presence_pct']} | Índice Híbrido: {summary['hybrid_flow_score']}")
        print(f"Recomendação: {summary['recommendation']}")
        return 0

    return 0


def _run_calc_cli(args: argparse.Namespace, repo: FlowRepository) -> int:
    tool = args.calc_tool
    if tool == "ohm":
        inputs = {"voltage": args.voltage, "current": args.current, "resistance": args.resistance}
        out = calc_ohm(**inputs)
    elif tool == "power":
        inputs = {"voltage": args.voltage, "current": args.current, "power_factor": args.pf, "three_phase": args.three_phase}
        out = calc_ac_power(**inputs)
    elif tool == "pfc":
        inputs = {
            "active_power_kw": args.kw,
            "pf_initial": args.pf_initial,
            "pf_target": args.pf_target,
            "voltage_v": args.voltage,
            "freq_hz": args.freq,
            "three_phase": not args.single_phase,
        }
        out = calc_pfc_capacitor(**inputs)
    elif tool == "divider":
        inputs = {"vin": args.vin, "r1_ohm": args.r1, "r2_ohm": args.r2, "r_load_ohm": args.rload}
        out = calc_voltage_divider(**inputs)
    elif tool == "rc":
        inputs = {"r_ohm": args.r, "c_uf": args.c_uf, "l_mh": args.l_mh}
        out = calc_rc_rl(**inputs)
    elif tool == "drop":
        inputs = {
            "current_a": args.current,
            "length_m": args.length,
            "voltage_v": args.voltage,
            "section_mm2": args.section,
            "material": args.material,
            "three_phase": not args.single_phase,
            "power_factor": args.pf,
        }
        out = calc_voltage_drop(**inputs)
    else:
        inputs = {"kind": args.kind, "value": args.value}
        out = convert_units(**inputs)

    repo.log_calculation(tool_name=tool, summary=str(out["summary"]), inputs=inputs, outputs=out)
    print(out["summary"])
    return 0
