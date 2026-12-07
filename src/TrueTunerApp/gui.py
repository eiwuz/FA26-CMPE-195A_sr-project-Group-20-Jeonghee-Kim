"""Tkinter interface for the StringSense tuner."""

from __future__ import annotations

import math
import tkinter as tk
from collections import deque
from dataclasses import replace
from tkinter import ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from audio import AudioSource
from servo import ServoController
from settings import SAMPLE_RATE
from tuner_math import PitchResult, detect_guitar_pitch


class TunerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("StringSense — Guitar Tuner")
        self.root.geometry("1050x760")
        self.root.minsize(850, 620)
        self.root.configure(bg="#10151d")
        self.audio = AudioSource()
        self.running = False
        self.selected_string = tk.StringVar(value="Auto")
        self.source = tk.StringVar(value="Simulator")
        self.status = tk.StringVar(value="Ready — press Start")
        self.note_text = tk.StringVar(value="—")
        self.frequency_text = tk.StringVar(value="— Hz")
        self.cents_text = tk.StringVar(value="0 cents")
        self.target_text = tk.StringVar(value="Choose a string or use Auto")
        self.confidence_text = tk.StringVar(value="0%")
        self.servo_text = tk.StringVar(value="Servo: disabled (dry run)")
        self.pitch_history = deque(maxlen=5)
        self.current_cents = 0.0
        self.servo = ServoController(dry_run=True)
        self._build_styles()
        self._build_layout()
        self.draw_gauge(0)
        self.root.after(80, self.process_audio)

    def _build_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#10151d")
        style.configure("Card.TFrame", background="#18212c")
        style.configure("TLabel", background="#10151d", foreground="#e8eef5")
        style.configure("Muted.TLabel", background="#18212c", foreground="#9daaba")
        style.configure("Title.TLabel", background="#10151d", foreground="#f7fbff", font=("Arial", 25, "bold"))
        style.configure("Value.TLabel", background="#18212c", foreground="#f7fbff", font=("Arial", 24, "bold"))
        style.configure("Small.TLabel", background="#10151d", foreground="#9daaba", font=("Arial", 10))
        style.configure("Accent.TButton", font=("Arial", 11, "bold"), padding=9)

    def _build_layout(self):
        outer = ttk.Frame(self.root, padding=24)
        outer.pack(fill="both", expand=True)
        self._build_header(outer)
        self._build_controls(outer)
        self._build_main_cards(outer)
        self._build_plots(outer)

    def _build_header(self, parent):
        header = ttk.Frame(parent)
        header.pack(fill="x", pady=(0, 18))
        ttk.Label(header, text="StringSense", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="EQUAL TEMPERAMENT • GUITAR TUNER", style="Small.TLabel").pack(side="left", padx=18, pady=(10, 0))
        ttk.Label(header, textvariable=self.status, style="Small.TLabel").pack(side="right", pady=(10, 0))

    def _build_controls(self, parent):
        controls = ttk.Frame(parent)
        controls.pack(fill="x", pady=(0, 14))
        ttk.Label(controls, text="Input:").pack(side="left")
        source_box = ttk.Combobox(controls, textvariable=self.source, values=("Simulator", "Microphone"), state="readonly", width=14)
        source_box.pack(side="left", padx=(7, 20))
        source_box.bind("<<ComboboxSelected>>", self.source_changed)
        ttk.Label(controls, text="String:").pack(side="left")
        string_box = ttk.Combobox(controls, textvariable=self.selected_string, values=("Auto", "Low E", "A", "D", "G", "B", "High E"), state="readonly", width=12)
        string_box.pack(side="left", padx=7)
        string_box.bind("<<ComboboxSelected>>", self.string_changed)
        self.start_button = ttk.Button(controls, text="Start", command=self.toggle_running, style="Accent.TButton")
        self.start_button.pack(side="right")

    def _build_main_cards(self, parent):
        main = ttk.Frame(parent)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=2)
        main.rowconfigure(0, weight=1)

        gauge_card = ttk.Frame(main, style="Card.TFrame", padding=20)
        gauge_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        ttk.Label(gauge_card, text="Tune one string at a time", style="Muted.TLabel").pack(anchor="w")
        self.gauge = tk.Canvas(gauge_card, height=330, bg="#18212c", highlightthickness=0)
        self.gauge.pack(fill="both", expand=True, pady=8)
        ttk.Label(gauge_card, textvariable=self.note_text, style="Value.TLabel").pack()
        ttk.Label(gauge_card, textvariable=self.frequency_text, style="Muted.TLabel").pack(pady=(2, 0))

        info_card = ttk.Frame(main, style="Card.TFrame", padding=18)
        info_card.grid(row=0, column=1, sticky="nsew")
        ttk.Label(info_card, text="Target note", style="Muted.TLabel").pack(anchor="w")
        ttk.Label(info_card, textvariable=self.target_text, style="Value.TLabel").pack(anchor="w", pady=(4, 22))
        ttk.Label(info_card, text="Pitch offset", style="Muted.TLabel").pack(anchor="w")
        ttk.Label(info_card, textvariable=self.cents_text, style="Value.TLabel").pack(anchor="w", pady=(4, 22))
        confidence_row = ttk.Frame(info_card, style="Card.TFrame")
        confidence_row.pack(fill="x", pady=(0, 12))
        ttk.Label(confidence_row, text="Signal confidence", style="Muted.TLabel").pack(side="left")
        ttk.Label(confidence_row, textvariable=self.confidence_text, style="Muted.TLabel").pack(side="right")
        self.confidence_bar = ttk.Progressbar(info_card, orient="horizontal", mode="determinate", maximum=100)
        self.confidence_bar.pack(fill="x", pady=(0, 12))
        ttk.Label(info_card, textvariable=self.servo_text, style="Muted.TLabel").pack(anchor="w", pady=(0, 12))
        ttk.Label(info_card, text="The needle should settle at 0 cents.", style="Muted.TLabel", wraplength=230).pack(anchor="w")
        ttk.Separator(info_card).pack(fill="x", pady=22)
        ttk.Label(info_card, text="Equal temperament", style="Muted.TLabel").pack(anchor="w")
        ttk.Label(info_card, text="f = 440 × 2^((m − 69) / 12)", style="Value.TLabel", font=("Arial", 13)).pack(anchor="w", pady=(6, 0))

    def _build_plots(self, parent):
        plots = ttk.Frame(parent, style="Card.TFrame", padding=12)
        plots.pack(fill="both", expand=True, pady=(14, 0))
        self.figure = Figure(figsize=(8, 2.2), dpi=100, facecolor="#18212c")
        self.wave_ax = self.figure.add_subplot(121)
        self.fft_ax = self.figure.add_subplot(122)
        self.canvas = FigureCanvasTkAgg(self.figure, master=plots)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.reset_plots()

    def source_changed(self, _event=None):
        self.pitch_history.clear()
        if self.running:
            self.stop()
        if self.source.get() == "Microphone" and not self.audio.microphone_available:
            self.status.set("Install sounddevice for microphone input")
        else:
            self.status.set("Ready — press Start")

    def string_changed(self, _event=None):
        self.pitch_history.clear()
        self.status.set("String changed — press Start" if not self.running else "Listening")

    def toggle_running(self):
        self.start() if not self.running else self.stop()

    def start(self):
        if self.source.get() == "Microphone":
            try:
                self.audio.start_microphone()
            except Exception as exc:
                self.status.set(f"Microphone error: {exc}")
                return
        self.running = True
        self.start_button.configure(text="Stop")
        self.status.set(f"Listening — {self.source.get().lower()}")

    def stop(self):
        self.running = False
        self.pitch_history.clear()
        self.audio.stop_microphone()
        self.start_button.configure(text="Start")
        self.status.set("Stopped")

    def process_audio(self):
        if self.running:
            samples = (self.audio.simulated_samples() if self.source.get() == "Simulator" else self.audio.microphone_samples())
            if samples is not None:
                result = detect_guitar_pitch(samples, SAMPLE_RATE, self.selected_string.get())
                self.update_display(samples, result)
        self.root.after(80, self.process_audio)

    def update_display(self, samples, result: PitchResult | None):
        if result is None:
            return
        self.pitch_history.append(result)
        smoothed_cents = float(np.mean([item.cents for item in self.pitch_history]))
        smoothed_frequency = float(np.mean([item.frequency for item in self.pitch_history]))
        result = replace(result, cents=smoothed_cents, frequency=smoothed_frequency)
        self.current_cents = result.cents
        self.note_text.set(result.note)
        self.target_text.set(f"{result.note} = {result.target_frequency:.2f} Hz")
        self.frequency_text.set(f"{result.frequency:.2f} Hz  •  target {result.target_frequency:.2f} Hz  •  {result.string_name}")
        self.cents_text.set(f"{result.cents:+.1f} cents")
        confidence = result.confidence * 100
        self.confidence_text.set(f"{confidence:.0f}%")
        self.confidence_bar.configure(value=confidence)
        self.servo_text.set(f"Servo dry run: {self.servo.update(result)}")
        self.status.set(self.pitch_status(result))
        self.draw_gauge(result.cents)
        self.plot_audio(samples)

    @staticmethod
    def pitch_status(result: PitchResult) -> str:
        if result.confidence < 0.20:
            return "Listening — low confidence"
        if abs(result.cents) <= 5:
            return "✓ IN TUNE"
        if result.cents < 0:
            return "FLAT — tighten"
        return "SHARP — loosen"

    def draw_gauge(self, cents):
        self.gauge.delete("all")
        width, height = max(self.gauge.winfo_width(), 500), max(self.gauge.winfo_height(), 300)
        cx, cy = width / 2, height * 0.79
        radius = min(width * 0.38, height * 0.67)
        self.gauge.create_arc(cx-radius, cy-radius, cx+radius, cy+radius, start=30, extent=120, style="arc", outline="#3a4654", width=18)
        # Green is the correct target pitch: it stays fixed at the center.
        target_angle = math.radians(90)
        target_inner, target_outer = radius - 36, radius - 4
        self.gauge.create_line(
            cx + target_inner * math.cos(target_angle),
            cy - target_inner * math.sin(target_angle),
            cx + target_outer * math.cos(target_angle),
            cy - target_outer * math.sin(target_angle),
            fill="#67e8b4",
            width=5,
        )
        for cents_tick in (-50, -25, 0, 25, 50):
            angle = math.radians(90 - cents_tick * 1.2)
            inner, outer = radius - 32, radius - 8
            x1, y1 = cx + inner * math.cos(angle), cy - inner * math.sin(angle)
            x2, y2 = cx + outer * math.cos(angle), cy - outer * math.sin(angle)
            self.gauge.create_line(x1, y1, x2, y2, fill="#dfe8f1" if cents_tick == 0 else "#718092", width=3)
            self.gauge.create_text(cx + (radius - 55) * math.cos(angle), cy - (radius - 55) * math.sin(angle), text=f"{cents_tick:+d}", fill="#9daaba", font=("Arial", 10))
        angle = math.radians(90 - float(np.clip(cents, -50, 50)) * 1.2)
        # Red is the pitch currently coming from the microphone.
        self.gauge.create_line(cx, cy, cx + (radius - 42) * math.cos(angle), cy - (radius - 42) * math.sin(angle), fill="#ff6875", width=5)
        self.gauge.create_oval(cx-8, cy-8, cx+8, cy+8, fill="#ff6875", outline="")
        self.gauge.create_text(cx, height - 16, text="flat                 IN TUNE                 sharp", fill="#9daaba", font=("Arial", 10))
        self.gauge.create_text(cx - 90, 18, text="● target", fill="#67e8b4", font=("Arial", 10))
        self.gauge.create_text(cx + 90, 18, text="● incoming", fill="#ff6875", font=("Arial", 10))

    def redraw_gauge(self):
        self.draw_gauge(self.current_cents)

    def reset_plots(self):
        for ax, title in ((self.wave_ax, "Time domain"), (self.fft_ax, "Frequency domain")):
            ax.set_facecolor("#18212c")
            ax.set_title(title, color="#dfe8f1", fontsize=10)
            ax.tick_params(colors="#9daaba", labelsize=8)
            for spine in ax.spines.values():
                spine.set_color("#3a4654")
        self.figure.tight_layout(pad=1.5)
        self.canvas.draw_idle()

    def plot_audio(self, samples):
        self.wave_ax.clear()
        self.fft_ax.clear()
        time = np.arange(len(samples)) / SAMPLE_RATE * 1000
        self.wave_ax.plot(time, samples, color="#67e8b4", linewidth=1)
        self.wave_ax.set_xlim(0, time[-1])
        self.wave_ax.set_ylim(-1.1, 1.1)
        spectrum = np.abs(np.fft.rfft(samples * np.hanning(len(samples))))
        frequencies = np.fft.rfftfreq(len(samples), 1 / SAMPLE_RATE)
        self.fft_ax.plot(frequencies, spectrum, color="#8ab4ff", linewidth=1)
        self.fft_ax.set_xlim(50, 1000)
        self.fft_ax.set_ylim(bottom=0)
        self.fft_ax.set_xlabel("Hz", color="#9daaba", fontsize=8)
        self.reset_plots()

