"""Expanded, zero-lag 6-Step Interactive Welcome & Detailed Guide for Lightning Game (v1.0)."""

from __future__ import annotations

import webbrowser
import tkinter as tk
import customtkinter as ctk

from . import preferences

FEEDBACK_FORM_URL = "https://google.com"

TOUR_STEPS = [
    (
        "Power & Profiles",
        "Step 1 of 6 — Independent CPU & GPU Power Profiles (AC vs. Battery)",
        "WHY IT MATTERS:\n"
        "In gaming and thin-and-light laptops, the CPU and GPU share the same copper heat pipes. When both run at 100% simultaneously, "
        "CPU heat saturates the heatsink and forces your GPU to drop boost clocks—causing sudden FPS drops.\n\n"
        "STEP-BY-STEP SETUP:\n"
        "1. Plugged In (AC): Set GPU Power to 'Extreme Overdrive (100%)' or 'Ultimate (100%)', and set CPU Power to 'Medium Power (70%)' or 'Performance Mode (90%)'.\n"
        "2. On Battery (DC): Set CPU & GPU to 'Efficiency / Battery Saver (30%)' or 'Low Power (45%)' for cool, silent operation and longer battery life.\n"
        "3. Permanent Lock: Click 'Save & Apply Power Profiles Permanently'—Windows writes these power limits directly into your active power scheme so they survive reboots.\n"
        "4. Quick Reset: Use 'Restore All Defaults' anytime if you want to revert to stock Windows scaling."
    ),
    (
        "CPU Tuning",
        "Step 2 of 6 — 4-Tier CPU Tuning, Core Unparking & Game Priority Boost",
        "WHY IT MATTERS:\n"
        "Modern Intel Core / Core Ultra, AMD Ryzen / Threadripper, and Qualcomm chips boost aggressively to 95°C–100°C for split-second bursts, "
        "which triggers thermal throttling and micro-stutters in open-world games.\n\n"
        "STEP-BY-STEP SETUP:\n"
        "1. Select Your Exact Hardware: Choose 1. Brand -> 2. Generation -> 3. System (Desktop PC, Gaming Laptop, or Standard Thin-and-Light Laptop) -> 4. Exact Model.\n"
        "2. Apply Thermal Cap + Unpark: Click 'Cool Gaming (99% Cap + Unpark)' (or 'Ultra-Cool 95% Cap') and press 'Save & Apply Changes Permanently' to keep all physical cores awake without Turbo heat spikes.\n"
        "3. Live Game Priority Boost: Launch your game, switch back here, click 'Refresh', pick your game's .exe, and click 'Boost to High Priority' so Windows schedules game threads ahead of background apps."
    ),
    (
        "GPU Tier & Display",
        "Step 3 of 6 — 145+ Individual GPU Profiles, VRAM Tiers & Windows HAGS",
        "WHY IT MATTERS:\n"
        "An 8GB GPU (like a GTX 1070, RTX 3070, or RTX 4060) hits a hard VRAM wall if textures or ray tracing are pushed too high, "
        "while dual-GPU SLI setups suffer severe frame-time stutter in modern DirectX 12 games.\n\n"
        "STEP-BY-STEP SETUP:\n"
        "1. Pick Your Exact Card: Choose 1. Brand (NVIDIA / AMD / Intel) -> 2. Series -> 3. System -> 4. Exact VRAM / Ti / Super / SLI Model.\n"
        "2. Check Windows Display Flags: Click 'Check Windows Game Mode & HAGS' to confirm Game Mode and Hardware-Accelerated GPU Scheduling are active.\n"
        "3. Lock Profile: Click 'Save & Apply GPU Profile Permanently' to save your hardware profile across updates and restarts."
    ),
    (
        "Game Config Booster",
        "Step 4 of 6 — Safe Multi-Engine Game Config Booster (.backup Protected)",
        "WHY IT MATTERS:\n"
        "Many PC games hide heavy Volumetric Fog, Super-Sampling Anti-Aliasing (SSAA), and unoptimized shadow cascades inside .ini and .xml config files "
        "that aren't exposed in the in-game graphics menu.\n\n"
        "STEP-BY-STEP SETUP:\n"
        "1. Scan Your Games: Launch a newly installed game once so it generates its settings file, then click 'Auto-Scan All PC Games' (or 'Browse Folder...').\n"
        "2. Choose a Preset: Pick '4K Crisp & High-FPS' (keeps textures sharp while trimming heavy fog/shadows) or 'Legacy GPU Max FPS' (+15–35% FPS).\n"
        "3. Safe Automatic Backups: Click 'Back up & apply selected profile'—Lightning Game always creates a timestamped .backup file right next to your original file."
    ),
    (
        "Upscaling",
        "Step 5 of 6 — Multi-Vendor Upscaling Center (AMD FSR / Intel XeSS / NVIDIA)",
        "WHY IT MATTERS:\n"
        "Rendering at 1080p internally and upscaling cleanly to a 4K or 1440p monitor cuts GPU shading workload by up to 50%—giving older and mid-range GPUs "
        "smooth 60+ FPS on high-resolution displays without blurry edges.\n\n"
        "STEP-BY-STEP SETUP:\n"
        "1. Select Upscaling Tech: Choose AMD FSR (works on almost all GPUs including GTX 10-series), Intel XeSS, or NVIDIA Image Scaling.\n"
        "2. Calculate Internal Render Resolution: Pick your Display Resolution (e.g., 4K UHD 3840x2160) and Quality/Performance preset to see your exact target render resolution (e.g., 1920x1080 at 50% scale).\n"
        "3. Apply Sharpening: Set Image Sharpening to 50%–70% in your GPU driver panel so distant details stay crisp."
    ),
    (
        "Crash & Stability",
        "Step 6 of 6 — 48-Hour Crash Scanner, System Tray & Task Manager Startup",
        "WHY IT MATTERS:\n"
        "When a game crashes to desktop or your screen flickers black, Windows Event Viewer logs the exact faulting executable, module, or GPU driver timeout (TDR).\n\n"
        "STEP-BY-STEP SETUP:\n"
        "1. Diagnose Crashes: Click 'Scan Recent Crashes (48h)' to pull recent game faults, GPU driver resets, or thermal shutdown events, and export a report to your Desktop.\n"
        "2. Zero-Lag System Tray Mode: Clicking the 'X' button hides Lightning Game to your Windows System Tray (next to the clock) at 0% idle CPU.\n"
        "3. Automatic Boot Startup: Flip on 'Start with Windows' in the top bar—Lightning Game registers cleanly in Task Manager -> Startup apps."
    ),
]

class WelcomeTourDialog(ctk.CTkToplevel):
    def __init__(self, parent) -> None:
        super().__init__(parent)
        self.parent_app = parent
        self.title("Welcome to Lightning Game (v1.0) — Detailed Interactive Guide")
        self.geometry("820x700")
        self.resizable(False, False)
        self.configure(fg_color="#0B0E14")
        self.transient(parent)
        self.grab_set()
        self._step_idx = -1

        self.heading = ctk.CTkLabel(
            self, text="GREETINGS! WELCOME TO LIGHTNING GAME",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#00f0ff"
        )
        self.heading.pack(pady=(18, 4))

        self.badge = ctk.CTkLabel(
            self, text="v1.0 EARLY RELEASE • ACTIVELY UNDER DEVELOPMENT",
            font=ctk.CTkFont(size=11, weight="bold"), text_color="#facc15",
            fg_color="#111827", corner_radius=6, padx=14, pady=4
        )
        self.badge.pack(pady=(0, 10))

        pills_row = ctk.CTkFrame(self, fg_color="transparent")
        pills_row.pack(pady=(0, 8))
        self.step_pills: list[ctk.CTkButton] = []
        pill_labels = ["1. Power", "2. CPU", "3. GPU", "4. Configs", "5. Upscale", "6. Tray & Logs"]
        for idx, lbl in enumerate(pill_labels):
            btn = ctk.CTkButton(
                pills_row, text=lbl, width=116, height=30, corner_radius=15,
                fg_color="#111827", hover_color="#0369a1", border_width=1, border_color="#1e293b",
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda i=idx: self._go_to_step(i)
            )
            btn.pack(side="left", padx=4)
            self.step_pills.append(btn)

        self.card = ctk.CTkFrame(self, fg_color="#101522", corner_radius=12, border_width=2, border_color="#00f0ff")
        self.card.pack(fill="both", expand=True, padx=26, pady=4)

        self.demo_canvas = tk.Canvas(self.card, width=740, height=104, bg="#090d16", highlightthickness=1, highlightbackground="#0284c7")
        self.demo_canvas.pack(fill="x", padx=14, pady=(12, 6))

        self.body_box = ctk.CTkTextbox(
            self.card, wrap="word", fg_color="#101522", border_width=0,
            font=ctk.CTkFont(size=13), text_color="#e2e8f0"
        )
        self.body_box.pack(fill="both", expand=True, padx=16, pady=(4, 10))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=26, pady=(8, 16))

        ctk.CTkButton(
            btn_row, text="Send Feedback (Google Form)", fg_color="#0369a1", hover_color="#00b4d8",
            font=ctk.CTkFont(weight="bold"), command=lambda: webbrowser.open(FEEDBACK_FORM_URL)
        ).pack(side="left")

        self.next_btn = ctk.CTkButton(
            btn_row, text="Start Detailed Tour (6 Steps) ->", fg_color="#facc15", hover_color="#eab308",
            text_color="#090d16", font=ctk.CTkFont(size=13, weight="bold"), command=self._next_step
        )
        self.next_btn.pack(side="right", padx=(8, 0))

        self.skip_btn = ctk.CTkButton(
            btn_row, text="Skip to App", fg_color="#1f2937", hover_color="#374151",
            command=self._finish
        )
        self.skip_btn.pack(side="right")

        self._render_welcome()

    def _draw_static_diagram(self) -> None:
        c = self.demo_canvas
        c.delete("all")
        w = 740
        diagrams = {
            -1: ("ALL-IN-ONE WINDOWS TUNING SUITE", "AC/DC Power  •  4-Tier CPU  •  145+ GPUs  •  Config Backups  •  FSR/XeSS  •  48h Crash Scanner"),
            0: ("INDEPENDENT AC / DC POWER SPLIT", "Plugged In (AC): GPU 100% Extreme Overdrive  +  CPU 70% Cool Thermal Cap"),
            1: ("THERMAL & PRIORITY OPTIMIZATION", "CPU Temp: 98°C Throttling  --->  76°C Cool Lock  +  All Physical Cores Unparked"),
            2: ("VRAM-MATCHED HARDWARE PROFILES", "145+ Individual NVIDIA / AMD / Intel Models  •  HAGS & Game Mode Verified"),
            3: ("SAFE CONFIG BOOSTER (.BACKUP)", "1. Auto-Saves settings.ini.backup   --->   2. Optimizes Fog & Shadows (+15–35% FPS)"),
            4: ("MULTI-VENDOR UPSCALING CALCULATOR", "1920x1080 Internal Render  >>>  AMD FSR / Intel XeSS  >>>  3840x2160 4K Crisp"),
            5: ("BACKGROUND SYSTEM TRAY & LOGS", "0% Idle System Tray Mode  •  Task Manager Startup  •  48h Event Log Crash Scanner"),
        }
        badge_txt, detail_txt = diagrams.get(self._step_idx, diagrams[-1])
        c.create_rectangle(16, 14, w - 16, 90, fill="#111827", outline="#00f0ff", width=2)
        c.create_text(w // 2, 34, text=badge_txt, fill="#facc15", font=("Segoe UI", 9, "bold"), width=600, justify="center")
        c.create_text(w // 2, 62, text=detail_txt, fill="#00f0ff", font=("Segoe UI", 9, "bold"), width=600, justify="center")

    def _render_welcome(self) -> None:
        self._draw_static_diagram()
        self.body_box.configure(state="normal")
        self.body_box.delete("1.0", "end")
        self.body_box.insert(
            "1.0",
            "Greetings! Welcome to Lightning Game — your all-in-one Windows gaming & thermal optimization cockpit.\n\n"
            "IMPORTANT v1.0 EARLY ACCESS NOTICE:\n"
            "• This is our first public version and is actively under development.\n"
            "• Some features (such as GPU wattage limits or Modern Standby power settings) may behave differently "
            "or be restricted by your laptop/desktop BIOS.\n"
            "• Continuous updates and improvements are on the way! If you encounter any bug or want a feature added, "
            "click 'Send Feedback (Google Form)' below so we can fix it as soon as possible.\n\n"
            "Click 'Start Detailed Tour (6 Steps) ->' below (or click any step pill 1–6 above) to explore every tool!"
        )
        self.body_box.configure(state="disabled")

    def _go_to_step(self, idx: int) -> None:
        self._step_idx = idx
        tab_name, title, desc = TOUR_STEPS[idx]
        try:
            self.parent_app.tabs.set(tab_name)
        except Exception:
            pass

        for i, pill in enumerate(self.step_pills):
            if i == idx:
                pill.configure(fg_color="#00f0ff", text_color="#090d16", border_color="#facc15")
            elif i < idx:
                pill.configure(fg_color="#0369a1", text_color="#ffffff", border_color="#00f0ff")
            else:
                pill.configure(fg_color="#111827", text_color="#94a3b8", border_color="#1e293b")

        self.heading.configure(text=title, font=ctk.CTkFont(size=17, weight="bold"))
        self._draw_static_diagram()
        self.body_box.configure(state="normal")
        self.body_box.delete("1.0", "end")
        self.body_box.insert("1.0", desc)
        self.body_box.configure(state="disabled")
        self.next_btn.configure(text="Finish Tour & Launch ->" if idx == len(TOUR_STEPS) - 1 else f"Next ({idx + 2}/6) ->")

    def _next_step(self) -> None:
        if self._step_idx + 1 >= len(TOUR_STEPS):
            self._finish()
        else:
            self._go_to_step(self._step_idx + 1)

    def _finish(self) -> None:
        preferences.save_pref("tour_completed", True)
        self.destroy()
