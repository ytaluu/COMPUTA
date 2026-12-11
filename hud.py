"""Mini-HUD flutuante em Tkinter para usar sobre KiCad, AutoCAD, EPLAN ou LTspice."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from voltflow.audio.noise import LocalNoisePlayer
from voltflow.core.flow_engine import compute_break_plan, elapsed_seconds_since
from voltflow.core.models import INTERRUPTION_LABELS
from voltflow.core.profiles import list_profiles
from voltflow.storage.repository import FlowRepository


def _format_hms(seconds: int) -> str:
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


class VoltFlowHudApp:
    """Janela compacta Always-On-Top para manter foco sem trocar de aplicativo."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.repo = FlowRepository(db_path=db_path)
        self.audio = LocalNoisePlayer()
        self.root = tk.Tk()
        self.root.title("VoltFlow Mini-HUD")
        self.root.geometry("380x440")
        self.root.configure(bg="#0b1016")
        self.root.attributes("-topmost", True)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind("<Escape>", lambda _e: self._on_close())

        self.always_on_top = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Standby")
        self.timer_var = tk.StringVar(value="00:00")
        self.meta_var = tk.StringVar(value="Defina 1 foco único para iniciar")
        self.title_var = tk.StringVar()
        self.profile_var = tk.StringVar(value="calculo")
        self.parking_var = tk.StringVar()
        self.note_var = tk.StringVar()
        self.interrupt_var = tk.StringVar(value=next(iter(INTERRUPTION_LABELS.keys())))

        self._build_ui()
        self._tick()

    def _build_ui(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#0b1016")
        style.configure("TLabel", background="#0b1016", foreground="#e6edf5", font=("Segoe UI", 9))
        style.configure("TButton", background="#172230", foreground="#e6edf5")

        main = tk.Frame(self.root, bg="#0b1016", padx=14, pady=12)
        main.pack(fill="both", expand=True)

        top_bar = tk.Frame(main, bg="#0b1016")
        top_bar.pack(fill="x")
        tk.Label(
            top_bar, text="VOLTFLOW HUD", bg="#0b1016", fg="#38bdf8",
            font=("Consolas", 11, "bold")
        ).pack(side="left")
        tk.Checkbutton(
            top_bar, text="Fixar no topo", variable=self.always_on_top,
            command=self._toggle_topmost, bg="#0b1016", fg="#8ea3b8",
            selectcolor="#121a24", activebackground="#0b1016", activeforeground="#e6edf5"
        ).pack(side="right")

        tk.Label(
            main, textvariable=self.timer_var, bg="#0b1016", fg="#22c55e",
            font=("Consolas", 30, "bold")
        ).pack(pady=(8, 0))
        tk.Label(
            main, textvariable=self.meta_var, bg="#0b1016", fg="#8ea3b8",
            wraplength=340, justify="center"
        ).pack(pady=(2, 10))

        # Controle de sessão rápido
        sess_box = tk.LabelFrame(
            main, text=" Sessão de Flow ", bg="#121a24", fg="#38bdf8", padx=10, pady=8
        )
        sess_box.pack(fill="x", pady=4)

        tk.Entry(
            sess_box, textvariable=self.title_var, bg="#0b1016", fg="#e6edf5",
            insertbackground="#38bdf8", relief="flat"
        ).pack(fill="x", pady=(0, 6))

        row_prof = tk.Frame(sess_box, bg="#121a24")
        row_prof.pack(fill="x")
        profiles = [p.key for p in list_profiles()]
        ttk.Combobox(
            row_prof, textvariable=self.profile_var, values=profiles, state="readonly", width=16
        ).pack(side="left")
        tk.Button(
            row_prof, text="Iniciar", command=self._start_session,
            bg="#163246", fg="#38bdf8", relief="flat", padx=10
        ).pack(side="left", padx=6)
        tk.Button(
            row_prof, text="Encerrar", command=self._stop_session,
            bg="#3b181b", fg="#fca5a5", relief="flat", padx=10
        ).pack(side="right")

        # Parking Lot
        park_box = tk.LabelFrame(
            main, text=" Parking Lot (Enter captura sem perder foco) ",
            bg="#121a24", fg="#f59e0b", padx=10, pady=8
        )
        park_box.pack(fill="x", pady=6)
        park_entry = tk.Entry(
            park_box, textvariable=self.parking_var, bg="#0b1016", fg="#e6edf5",
            insertbackground="#f59e0b", relief="flat"
        )
        park_entry.pack(fill="x")
        park_entry.bind("<Return>", lambda _e: self._add_parking())

        # Nota & Interrupção
        note_box = tk.LabelFrame(
            main, text=" Bancada & Quebras ", bg="#121a24", fg="#38bdf8", padx=10, pady=8
        )
        note_box.pack(fill="x", pady=6)
        note_entry = tk.Entry(
            note_box, textvariable=self.note_var, bg="#0b1016", fg="#e6edf5",
            insertbackground="#38bdf8", relief="flat"
        )
        note_entry.pack(fill="x", pady=(0, 6))
        note_entry.bind("<Return>", lambda _e: self._add_note())

        int_row = tk.Frame(note_box, bg="#121a24")
        int_row.pack(fill="x")
        ttk.Combobox(
            int_row, textvariable=self.interrupt_var,
            values=list(INTERRUPTION_LABELS.keys()), state="readonly", width=18
        ).pack(side="left")
        tk.Button(
            int_row, text="Registrar Quebra", command=self._log_interruption,
            bg="#172230", fg="#e6edf5", relief="flat", padx=8
        ).pack(side="right")

        # Áudio
        audio_row = tk.Frame(main, bg="#0b1016")
        audio_row.pack(fill="x", pady=8)
        tk.Button(
            audio_row, text="Ruído Marrom", command=lambda: self._toggle_noise("brown"),
            bg="#172230", fg="#e6edf5", relief="flat", padx=10
        ).pack(side="left")
        tk.Button(
            audio_row, text="Ruído Rosa", command=lambda: self._toggle_noise("pink"),
            bg="#172230", fg="#e6edf5", relief="flat", padx=10
        ).pack(side="left", padx=6)
        tk.Button(
            audio_row, text="Parar Áudio", command=self.audio.stop,
            bg="#172230", fg="#8ea3b8", relief="flat", padx=10
        ).pack(side="right")

    def _toggle_topmost(self) -> None:
        self.root.attributes("-topmost", self.always_on_top.get())

    def _start_session(self) -> None:
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("VoltFlow", "Digite o foco único antes de iniciar.")
            return
        try:
            self.repo.start_session(title=title, profile_key=self.profile_var.get())
            self.title_var.set("")
        except ValueError as exc:
            messagebox.showerror("VoltFlow", str(exc))

    def _stop_session(self) -> None:
        try:
            s = self.repo.stop_session(where_stopped="Pausa via Mini-HUD")
            plan = compute_break_plan(s.focused_seconds, s.profile_key)
            messagebox.showinfo(
                "Sessão Encerrada",
                f"Tempo focado: {round(s.focused_seconds/60, 1)} min\n"
                f"Pausa sugerida: {plan['recommended_break_minutes']} min\n"
                f"{plan['eye_rest_message']}",
            )
        except ValueError as exc:
            messagebox.showerror("VoltFlow", str(exc))

    def _add_parking(self) -> None:
        txt = self.parking_var.get().strip()
        if not txt:
            return
        self.repo.add_parking_item(txt)
        self.parking_var.set("")
        self.meta_var.set(f"Capturado no Parking Lot: {txt[:36]}")

    def _add_note(self) -> None:
        txt = self.note_var.get().strip()
        if not txt:
            return
        try:
            self.repo.add_bench_note(txt)
            self.note_var.set("")
            self.meta_var.set("Nota salva no caderno da sessão.")
        except ValueError as exc:
            messagebox.showerror("VoltFlow", str(exc))

    def _log_interruption(self) -> None:
        try:
            self.repo.log_interruption(self.interrupt_var.get())
            self.meta_var.set(f"Quebra registrada: {self.interrupt_var.get()}")
        except ValueError as exc:
            messagebox.showerror("VoltFlow", str(exc))

    def _toggle_noise(self, kind: str) -> None:
        if not self.audio.start(kind):
            messagebox.showinfo("VoltFlow", "Áudio local via winsound disponível apenas no Windows.")

    def _tick(self) -> None:
        active = self.repo.get_active_session()
        if active:
            elapsed = elapsed_seconds_since(active.started_at)
            self.timer_var.set(_format_hms(elapsed))
            self.meta_var.set(f"[{active.profile_key}] {active.title}")
        else:
            self.timer_var.set("00:00")
            last = self.repo.get_last_completed_session()
            if last and last.next_step:
                self.meta_var.set(f"Último próximo passo: {last.next_step}")
            else:
                self.meta_var.set("Standby — defina 1 foco único e inicie")
        self.root.after(1000, self._tick)

    def _on_close(self) -> None:
        self.audio.stop()
        self.repo.close()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def launch_hud(db_path: str | Path | None = None) -> None:
    """Inicia a janela flutuante Mini-HUD em Tkinter."""
    app = VoltFlowHudApp(db_path=db_path)
    app.run()
