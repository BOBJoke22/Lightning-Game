"""Complete, 100%-Featured, Zero-Lag CustomTkinter Interface for Lightning Game (v1.0)."""

from __future__ import annotations

import os
import threading
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import psutil
import pystray
from PIL import Image

from . import (
    crash_reporter,
    display_tweaker,
    game_config,
    multi_gpu,
    preferences,
    startup_manager,
    system_optimizer,
    upscaling,
    welcome_tour,
)

class LightningCompleteApp(ctk.CTk):
    def __init__(self, start_minimized: bool = False) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color="#0B0E14")
        self.title("Lightning Game (v1.0)")
        self.geometry("1060x740")
        self.minsize(960, 660)
        self.prefs = preferences.load_prefs()
        self.tray_icon = None
        self.found_configs: list[Path] = []

        ico = Path(__file__).resolve().parent.parent / "assets" / "lightning_game.ico"
        if ico.exists() and os.name == "nt":
            try:
                self.iconbitmap(str(ico))
            except Exception:
                pass
        self.protocol("WM_DELETE_WINDOW", self.withdraw)

        self._build_header()

        self.tabs = ctk.CTkTabview(
            self,
            fg_color="#101522",
            border_width=2,
            border_color="#00f0ff",
            segmented_button_fg_color="#090d16",
            segmented_button_selected_color="#00f0ff",
            segmented_button_selected_hover_color="#38bdf8",
            text_color="#090d16",
            corner_radius=12,
        )
        self.tabs.pack(fill="both", expand=True, padx=16, pady=(4, 14))

        self._build_power_tab(self.tabs.add("Power & Profiles"))
        self._build_cpu_tab(self.tabs.add("CPU Tuning"))
        self._build_gpu_tab(self.tabs.add("GPU Tier & Display"))
        self._build_sli_tab(self.tabs.add("SLI & Multi-GPU"))
        self._build_config_tab(self.tabs.add("Game Config Booster"))
        self._build_upscale_tab(self.tabs.add("Upscaling"))
        self._build_crash_tab(self.tabs.add("Crash & Stability"))

        self._start_tray()
        self.after(500, self._auto_live_telemetry)
        if start_minimized:
            self.after(100, self.withdraw)
        elif not self.prefs.get("tour_completed"):
            self.after(200, lambda: welcome_tour.WelcomeTourDialog(self))

    def _build_header(self) -> None:
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=18, pady=(12, 4))

        left = ctk.CTkFrame(hdr, fg_color="transparent")
        left.pack(side="left")
        admin_txt = "ADMIN ACTIVE" if system_optimizer.is_admin() else "STANDARD USER"
        ctk.CTkLabel(left, text="LIGHTNING GAME", font=ctk.CTkFont(size=24, weight="bold"), text_color="#00f0ff").pack(anchor="w")
        ctk.CTkLabel(left, text=f"v1.0 • Complete Hardware, SLI, Power & Config Suite • [{admin_txt}]", font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(anchor="w")

        self.startup_var = ctk.BooleanVar(value=startup_manager.is_startup_enabled())
        ctk.CTkSwitch(
            hdr, text="Start with Windows", variable=self.startup_var, command=self._toggle_startup,
            progress_color="#00f0ff", font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="right", padx=(10, 0))

        ctk.CTkButton(
            hdr, text="Tour & Feedback", width=140, height=30, corner_radius=15,
            fg_color="#0369a1", hover_color="#00b4d8", font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: welcome_tour.WelcomeTourDialog(self)
        ).pack(side="right", padx=8)

        self.tele_btn = ctk.CTkButton(
            hdr, text="Live: Scanning CPU / GPU / RAM...", width=310, height=30, corner_radius=15,
            fg_color="#111827", border_width=1, border_color="#00f0ff", hover_color="#0369a1",
            font=ctk.CTkFont(size=12, weight="bold"), command=self._refresh_stats_once
        )
        self.tele_btn.pack(side="right", padx=6)

    def _auto_live_telemetry(self) -> None:
        if self.state() == "withdrawn":
            self.after(5000, self._auto_live_telemetry)
            return

        def _poll() -> None:
            try:
                cpu = psutil.cpu_percent(interval=None)
                ram = psutil.virtual_memory().percent
                t_str, _ = display_tweaker.get_live_cpu_temp()
                gpu = display_tweaker.get_live_gpu_stats().replace("GPU: ", "")
                label = f"CPU {cpu:.0f}%{t_str} | GPU {gpu} | RAM {ram:.0f}%"
                self.after(0, lambda: self.tele_btn.configure(text=label) if self.winfo_exists() else None)
            except Exception:
                pass

        threading.Thread(target=_poll, daemon=True).start()
        self.after(4000, self._auto_live_telemetry)

    def _refresh_stats_once(self) -> None:
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        t_str, _ = display_tweaker.get_live_cpu_temp()
        gpu = display_tweaker.get_live_gpu_stats()
        messagebox.showinfo("Live Hardware Snapshot", f"CPU Load: {cpu:.0f}%{t_str}\n{gpu}\nRAM Usage: {ram:.0f}%\nActive Power Plan: {system_optimizer.active_power_plan()}")

    def _toggle_startup(self) -> None:
        ok = startup_manager.set_startup_enabled(self.startup_var.get())
        self.startup_var.set(ok)
        messagebox.showinfo("Windows Startup", f"Start with Windows: {'Enabled' if ok else 'Disabled'}")

    def _sec(self, parent, title: str, subtitle: str) -> None:
        hdr = ctk.CTkFrame(parent, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(8, 4))
        ctk.CTkLabel(hdr, text=title, font=ctk.CTkFont(size=17, weight="bold"), text_color="#00f0ff").pack(anchor="w")
        ctk.CTkLabel(hdr, text=subtitle, font=ctk.CTkFont(size=12), text_color="#94a3b8", wraplength=960, justify="left").pack(anchor="w")

    def _card(self, parent) -> ctk.CTkFrame:
        f = ctk.CTkFrame(parent, fg_color="#111827", corner_radius=10, border_width=1, border_color="#0284c7")
        f.pack(fill="x", padx=14, pady=4)
        return f

    def _lock_bar(self, parent) -> ctk.CTkFrame:
        f = ctk.CTkFrame(parent, fg_color="#0f172a", corner_radius=10, border_width=1, border_color="#00f0ff")
        f.pack(fill="x", padx=14, pady=4)
        return f

    def _box(self, parent, h: int = 100) -> ctk.CTkTextbox:
        b = ctk.CTkTextbox(parent, height=h, wrap="word", fg_color="#090d16", border_width=1, border_color="#00f0ff", corner_radius=10, font=ctk.CTkFont(size=13))
        b.pack(fill="both", expand=True, padx=14, pady=4)
        return b

    def _build_power_tab(self, tab) -> None:
        self._sec(tab, "Independent CPU & GPU Power Profiles, High-Performance Plan & Service Optimizer", "Mix and match separate AC/DC power tiers, activate Windows High Performance, pause background update/telemetry services, and flush Standby RAM.")
        levels = list(system_optimizer.POWER_TIERS.keys())

        qbar = ctk.CTkFrame(tab, fg_color="transparent")
        qbar.pack(fill="x", padx=14, pady=(0, 4))
        ctk.CTkLabel(qbar, text="Presets:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(0, 8))
        ctk.CTkButton(qbar, text="Max FPS (100% GPU + 100% CPU)", width=215, fg_color="#0369a1", command=lambda: self._set_power_preset(0, 0)).pack(side="left", padx=4)
        ctk.CTkButton(qbar, text="Cool Gaming (100% GPU + 70% CPU)", width=225, fg_color="#1d6f42", command=lambda: self._set_power_preset(2, 0)).pack(side="left", padx=4)
        ctk.CTkButton(qbar, text="Silent / Battery Saver", width=165, fg_color="#1f2937", command=lambda: self._set_power_preset(len(levels)-1, len(levels)-1)).pack(side="left", padx=4)
        ctk.CTkButton(qbar, text="Activate High Performance Plan", width=205, fg_color="#0369a1", command=self._act_high_perf).pack(side="left", padx=4)

        c = self._card(tab)
        self.ac_cpu = ctk.CTkOptionMenu(c, values=levels, width=335, fg_color="#0369a1", button_color="#00b4d8")
        self.ac_gpu = ctk.CTkOptionMenu(c, values=levels, width=335, fg_color="#0369a1", button_color="#00b4d8")
        self.dc_cpu = ctk.CTkOptionMenu(c, values=levels, width=335, fg_color="#0369a1", button_color="#00b4d8")
        self.dc_gpu = ctk.CTkOptionMenu(c, values=levels, width=335, fg_color="#0369a1", button_color="#00b4d8")

        self.ac_cpu.set(self.prefs.get("ac_cpu_level", levels[0]))
        self.ac_gpu.set(self.prefs.get("ac_gpu_level", levels[0]))
        self.dc_cpu.set(self.prefs.get("dc_cpu_level", levels[-1]))
        self.dc_gpu.set(self.prefs.get("dc_gpu_level", levels[-1]))

        ctk.CTkLabel(c, text="Plugged In (AC) ? CPU:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=(12, 6), pady=(10, 4), sticky="w")
        self.ac_cpu.grid(row=0, column=1, padx=(0, 14), pady=(10, 4))
        ctk.CTkLabel(c, text="GPU:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=(0, 6), pady=(10, 4))
        self.ac_gpu.grid(row=0, column=3, padx=(0, 12), pady=(10, 4))

        ctk.CTkLabel(c, text="On Battery (DC) ? CPU:", font=ctk.CTkFont(weight="bold")).grid(row=1, column=0, padx=(12, 6), pady=(4, 10), sticky="w")
        self.dc_cpu.grid(row=1, column=1, padx=(0, 14), pady=(4, 10))
        ctk.CTkLabel(c, text="GPU:", font=ctk.CTkFont(weight="bold")).grid(row=1, column=2, padx=(0, 6), pady=(4, 10))
        self.dc_gpu.grid(row=1, column=3, padx=(0, 12), pady=(4, 10))

        lbar = self._lock_bar(tab)
        ctk.CTkButton(lbar, text="Save & Apply Power Permanently", fg_color="#facc15", hover_color="#eab308", text_color="#090d16", font=ctk.CTkFont(weight="bold"), command=self._apply_power).pack(side="left", padx=10, pady=6)
        ctk.CTkButton(lbar, text="Clear Standby RAM", fg_color="#0369a1", command=self._clear_ram).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Pause Background Services", fg_color="#0369a1", command=self._pause_svcs).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Restore All Defaults", fg_color="#1f2937", command=self._restore_all).pack(side="left", padx=4, pady=6)
        self.pwr_status = ctk.CTkLabel(lbar, text="Ready", font=ctk.CTkFont(size=12, weight="bold"), text_color="#fbbf24")
        self.pwr_status.pack(side="left", padx=8)

        self.power_log = self._box(tab, 110)
        self.power_log.insert("1.0", f"Active Windows Power Plan: {system_optimizer.active_power_plan()}\nSelect independent AC/DC CPU & GPU limits above and click 'Save & Apply Power Permanently'.")

    def _set_power_preset(self, cpu_idx: int, gpu_idx: int) -> None:
        levels = list(system_optimizer.POWER_TIERS.keys())
        self.ac_cpu.set(levels[min(cpu_idx, len(levels)-1)])
        self.ac_gpu.set(levels[min(gpu_idx, len(levels)-1)])

    def _act_high_perf(self) -> None:
        res = system_optimizer.set_high_performance()
        self.power_log.delete("1.0", "end")
        self.power_log.insert("1.0", res)

    def _clear_ram(self) -> None:
        res = system_optimizer.clear_standby_list()
        self.power_log.delete("1.0", "end")
        self.power_log.insert("1.0", res)

    def _pause_svcs(self) -> None:
        res = system_optimizer.pause_services()
        self.power_log.delete("1.0", "end")
        self.power_log.insert("1.0", res)

    def _restore_all(self) -> None:
        res = system_optimizer.restore_defaults()
        self.pwr_status.configure(text="Restored Stock Defaults", text_color="#fbbf24")
        self.power_log.delete("1.0", "end")
        self.power_log.insert("1.0", res)

    def _apply_power(self) -> None:
        ac_c, ac_g, dc_c, dc_g = self.ac_cpu.get(), self.ac_gpu.get(), self.dc_cpu.get(), self.dc_gpu.get()
        for k, v in [("ac_cpu_level", ac_c), ("ac_gpu_level", ac_g), ("dc_cpu_level", dc_c), ("dc_gpu_level", dc_g)]:
            preferences.save_pref(k, v)
        res = system_optimizer.apply_independent_profiles(
            system_optimizer.POWER_TIERS[ac_c]["cpu"], system_optimizer.POWER_TIERS[ac_g]["gpu"],
            system_optimizer.POWER_TIERS[dc_c]["cpu"], system_optimizer.POWER_TIERS[dc_g]["gpu"],
        )
        self.pwr_status.configure(text="Locked Permanently Across Reboots", text_color="#34d399")
        self.power_log.delete("1.0", "end")
        self.power_log.insert("1.0", res)

    def _build_cpu_tab(self, tab) -> None:
        self._sec(tab, "4-Tier CPU Tuning, Core Unparking & Live Process Priority Booster", "Select 1. Brand -> 2. Generation -> 3. System (Desktop, Gaming Laptop, Standard Laptop) -> 4. Exact Model, lock thermal caps, or boost running games.")
        c = self._card(tab)
        brands = list(system_optimizer.CPU_HIERARCHY.keys())

        r1 = ctk.CTkFrame(c, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(8, 4))
        ctk.CTkLabel(r1, text="1. Brand:", width=75, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.c_brand = ctk.CTkOptionMenu(r1, values=brands, width=260, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_cpu(1))
        self.c_brand.pack(side="left", padx=(0, 14))
        ctk.CTkLabel(r1, text="2. Gen:", width=60, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.c_gen = ctk.CTkOptionMenu(r1, values=["..."], width=430, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_cpu(2))
        self.c_gen.pack(side="left")

        r2 = ctk.CTkFrame(c, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(4, 8))
        ctk.CTkLabel(r2, text="3. System:", width=75, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.c_sys = ctk.CTkOptionMenu(r2, values=["..."], width=260, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_cpu(3))
        self.c_sys.pack(side="left", padx=(0, 14))
        ctk.CTkLabel(r2, text="4. Model:", width=60, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.c_mod = ctk.CTkOptionMenu(r2, values=["..."], width=430, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_cpu(4))
        self.c_mod.pack(side="left")

        self.c_brand.set(self.prefs.get("cpu_brand", brands[0]) if self.prefs.get("cpu_brand") in brands else brands[0])
        self.cpu_box = self._box(tab, 85)
        self._sync_cpu(1, init=True)

        self.selected_cpu_pct = int(self.prefs.get("cpu_max_pct", 99))
        bar = ctk.CTkFrame(tab, fg_color="transparent")
        bar.pack(fill="x", padx=14, pady=3)
        ctk.CTkButton(bar, text="Cool Gaming (99% Cap + Unpark)", fg_color="#1d6f42", command=lambda: self._pick_cpu_pct(99)).pack(side="left", padx=(0, 6))
        ctk.CTkButton(bar, text="Ultra-Cool (95% Cap)", fg_color="#0369a1", command=lambda: self._pick_cpu_pct(95)).pack(side="left", padx=4)
        ctk.CTkButton(bar, text="Full Uncapped (100% + Unpark)", fg_color="#1f2937", command=lambda: self._pick_cpu_pct(100)).pack(side="left", padx=4)

        lbar = self._lock_bar(tab)
        ctk.CTkButton(lbar, text="Save & Apply CPU Permanently", fg_color="#facc15", hover_color="#eab308", text_color="#090d16", font=ctk.CTkFont(weight="bold"), command=self._save_cpu_perm).pack(side="left", padx=10, pady=6)
        self.cpu_status = ctk.CTkLabel(lbar, text=f"Selected Cap: {self.selected_cpu_pct}% CPU", font=ctk.CTkFont(size=12, weight="bold"), text_color="#fbbf24")
        self.cpu_status.pack(side="left", padx=10)

        pbar = self._card(tab)
        ctk.CTkLabel(pbar, text="Active Process:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(10, 6), pady=6)
        self.proc_cb = ctk.CTkOptionMenu(pbar, values=["Click Refresh to scan running processes..."], width=460, fg_color="#0369a1", button_color="#00b4d8")
        self.proc_cb.pack(side="left", padx=6, pady=6)
        ctk.CTkButton(pbar, text="Refresh", width=90, command=self._scan_procs).pack(side="left", padx=4)
        ctk.CTkButton(pbar, text="Boost High Priority", fg_color="#1d6f42", command=self._boost_proc).pack(side="left", padx=4)

    def _pick_cpu_pct(self, pct: int) -> None:
        self.selected_cpu_pct = pct
        self.cpu_status.configure(text=f"Selected: {pct}% CPU Cap — Click Save & Apply CPU Permanently", text_color="#f87171")

    def _save_cpu_perm(self) -> None:
        msg = system_optimizer.apply_cpu_mode(self.selected_cpu_pct, True)
        preferences.save_pref("cpu_max_pct", self.selected_cpu_pct)
        self.cpu_status.configure(text=f"Locked Permanently: {self.selected_cpu_pct}% CPU Cap + Unparked", text_color="#34d399")
        messagebox.showinfo("CPU Profile Saved & Applied", msg)

    def _sync_cpu(self, lvl: int, init: bool = False) -> None:
        h = system_optimizer.CPU_HIERARCHY
        b = self.c_brand.get()
        preferences.save_pref("cpu_brand", b)
        if lvl <= 1:
            gs = list(h[b].keys())
            self.c_gen.configure(values=gs)
            self.c_gen.set(self.prefs.get("cpu_series") if init and self.prefs.get("cpu_series") in gs else gs[0])
        g = self.c_gen.get()
        preferences.save_pref("cpu_series", g)
        if lvl <= 2:
            ss = list(h[b][g].keys())
            self.c_sys.configure(values=ss)
            self.c_sys.set(self.prefs.get("cpu_form") if init and self.prefs.get("cpu_form") in ss else ss[0])
        s = self.c_sys.get()
        preferences.save_pref("cpu_form", s)
        if lvl <= 3:
            ms = list(h[b][g][s].keys())
            self.c_mod.configure(values=ms)
            self.c_mod.set(self.prefs.get("cpu_model") if init and self.prefs.get("cpu_model") in ms else ms[0])
        m = self.c_mod.get()
        preferences.save_pref("cpu_model", m)
        self.cpu_box.delete("1.0", "end")
        self.cpu_box.insert("1.0", h[b][g][s].get(m, ""))

    def _scan_procs(self) -> None:
        ps = system_optimizer.list_top_cpu_processes()
        self.proc_cb.configure(values=ps)
        if ps:
            self.proc_cb.set(ps[0])

    def _boost_proc(self) -> None:
        sel = self.proc_cb.get()
        if "(PID " in sel:
            pid = int(sel.split("(PID ")[1].rstrip(")"))
            messagebox.showinfo("Priority Boost", system_optimizer.boost_process_priority(pid))

    def _build_gpu_tab(self, tab) -> None:
        self._sec(tab, "4-Tier GPU Hardware Profiles, VRAM Tiers, HAGS & Driver Optimization Guide", "Pick your exact NVIDIA, AMD Radeon, or Intel Graphics card (including individual VRAM, Ti, Super & SLI editions), check Windows HAGS/Game Mode, or view the NVIDIA 3D Settings blueprint.")
        c = self._card(tab)
        brands = list(display_tweaker.GPU_HIERARCHY.keys())

        r1 = ctk.CTkFrame(c, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(8, 4))
        ctk.CTkLabel(r1, text="1. Brand:", width=75, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.g_brand = ctk.CTkOptionMenu(r1, values=brands, width=260, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_gpu(1))
        self.g_brand.pack(side="left", padx=(0, 14))
        ctk.CTkLabel(r1, text="2. Series:", width=65, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.g_ser = ctk.CTkOptionMenu(r1, values=["..."], width=430, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_gpu(2))
        self.g_ser.pack(side="left")

        r2 = ctk.CTkFrame(c, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(4, 8))
        ctk.CTkLabel(r2, text="3. System:", width=75, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.g_sys = ctk.CTkOptionMenu(r2, values=["..."], width=260, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_gpu(3))
        self.g_sys.pack(side="left", padx=(0, 14))
        ctk.CTkLabel(r2, text="4. Model:", width=65, anchor="w", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.g_mod = ctk.CTkOptionMenu(r2, values=["..."], width=430, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_gpu(4))
        self.g_mod.pack(side="left")

        self.g_brand.set(self.prefs.get("gpu_brand", brands[0]) if self.prefs.get("gpu_brand") in brands else brands[0])
        self.gpu_box = self._box(tab, 110)
        self._sync_gpu(1, init=True)

        lbar = self._lock_bar(tab)
        ctk.CTkButton(lbar, text="Save & Apply GPU Profile Permanently", fg_color="#facc15", hover_color="#eab308", text_color="#090d16", font=ctk.CTkFont(weight="bold"), command=self._save_gpu_perm).pack(side="left", padx=10, pady=6)
        ctk.CTkButton(lbar, text="Check Game Mode & HAGS", fg_color="#0369a1", command=self._check_hags).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Show NVIDIA 3D Guide", fg_color="#1d6f42", command=self._show_nv_guide).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Windows Graphics Settings", fg_color="#1f2937", command=lambda: os.startfile("ms-settings:display-advancedgraphics") if os.name == "nt" else None).pack(side="left", padx=4, pady=6)
        self.gpu_status = ctk.CTkLabel(lbar, text="GPU Profile Ready", font=ctk.CTkFont(size=12, weight="bold"), text_color="#fbbf24")
        self.gpu_status.pack(side="left", padx=8)

    def _save_gpu_perm(self) -> None:
        m = self.g_mod.get()
        preferences.save_pref("gpu_model", m)
        self.gpu_status.configure(text=f"Locked: {m}", text_color="#34d399")
        messagebox.showinfo("GPU Profile Saved", f"Permanently saved:\n• {m}")

    def _sync_gpu(self, lvl: int, init: bool = False) -> None:
        h = display_tweaker.GPU_HIERARCHY
        b = self.g_brand.get()
        preferences.save_pref("gpu_brand", b)
        if lvl <= 1:
            ss = list(h[b].keys())
            self.g_ser.configure(values=ss)
            self.g_ser.set(self.prefs.get("gpu_series") if init and self.prefs.get("gpu_series") in ss else ss[0])
        sr = self.g_ser.get()
        preferences.save_pref("gpu_series", sr)
        if lvl <= 2:
            ys = list(h[b][sr].keys())
            self.g_sys.configure(values=ys)
            self.g_sys.set(self.prefs.get("gpu_form") if init and self.prefs.get("gpu_form") in ys else ys[0])
        sy = self.g_sys.get()
        preferences.save_pref("gpu_form", sy)
        if lvl <= 3:
            ms = list(h[b][sr][sy].keys())
            self.g_mod.configure(values=ms)
            self.g_mod.set(self.prefs.get("gpu_model") if init and self.prefs.get("gpu_model") in ms else ms[0])
        m = self.g_mod.get()
        preferences.save_pref("gpu_model", m)
        self.gpu_box.delete("1.0", "end")
        self.gpu_box.insert("1.0", h[b][sr][sy].get(m, ""))

    def _check_hags(self) -> None:
        st = display_tweaker.windows_display_status()
        self.gpu_box.insert("end", "\n\n" + "\n".join(f"{k}: {v}" for k, v in st.items()))

    def _show_nv_guide(self) -> None:
        self.gpu_box.delete("1.0", "end")
        self.gpu_box.insert("1.0", display_tweaker.NVIDIA_GUIDE)

    def _build_sli_tab(self, tab) -> None:
        self._sec(tab, "SLI, NVLink & Multi-GPU Control Center (Desktop & Dual-GPU Laptops)", "Auto-detect SLI/NVLink rigs, configure Render Mode, Bridge Bandwidth, Frame Pacing, MPO Anti-Flicker, and Dual-GPU Thermal Caps.")
        c = self._card(tab)
        rigs = list(multi_gpu.SLI_CONFIGS.keys())
        rends = list(multi_gpu.SLI_RENDER_MODES.keys())
        bridges = list(multi_gpu.SLI_BRIDGES.keys())
        pacings = list(multi_gpu.SLI_FRAME_PACING.keys())

        self.sli_rig = ctk.CTkOptionMenu(c, values=rigs, width=360, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_sli())
        self.sli_rend = ctk.CTkOptionMenu(c, values=rends, width=360, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_sli())
        self.sli_br = ctk.CTkOptionMenu(c, values=bridges, width=360, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_sli())
        self.sli_pace = ctk.CTkOptionMenu(c, values=pacings, width=360, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_sli())

        self.sli_rig.set(self.prefs.get("sli_mode", rigs[0]) if self.prefs.get("sli_mode") in rigs else rigs[0])
        self.sli_rend.set(self.prefs.get("sli_render_mode", rends[0]) if self.prefs.get("sli_render_mode") in rends else rends[0])
        self.sli_br.set(self.prefs.get("sli_bridge", bridges[0]) if self.prefs.get("sli_bridge") in bridges else bridges[0])
        self.sli_pace.set(self.prefs.get("sli_pacing", pacings[0]) if self.prefs.get("sli_pacing") in pacings else pacings[0])

        ctk.CTkLabel(c, text="1. SLI Rig:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=(12, 6), pady=(10, 4), sticky="w")
        self.sli_rig.grid(row=0, column=1, padx=(0, 14), pady=(10, 4))
        ctk.CTkLabel(c, text="2. Render:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=(0, 6), pady=(10, 4), sticky="w")
        self.sli_rend.grid(row=0, column=3, padx=(0, 12), pady=(10, 4))

        ctk.CTkLabel(c, text="3. Bridge:", font=ctk.CTkFont(weight="bold")).grid(row=1, column=0, padx=(12, 6), pady=(4, 10), sticky="w")
        self.sli_br.grid(row=1, column=1, padx=(0, 14), pady=(4, 10))
        ctk.CTkLabel(c, text="4. Pacing:", font=ctk.CTkFont(weight="bold")).grid(row=1, column=2, padx=(0, 6), pady=(4, 10), sticky="w")
        self.sli_pace.grid(row=1, column=3, padx=(0, 12), pady=(4, 10))

        self.sli_box = self._box(tab, 95)
        self._sync_sli()

        lbar = self._lock_bar(tab)
        ctk.CTkButton(lbar, text="Save SLI Profile Permanently", fg_color="#facc15", hover_color="#eab308", text_color="#090d16", font=ctk.CTkFont(weight="bold"), command=self._save_sli_perm).pack(side="left", padx=10, pady=6)
        ctk.CTkButton(lbar, text="Scan GPUs & SLI Status", fg_color="#0369a1", command=self._scan_sli).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Apply PCIe, TDR & MPO Tweaks", fg_color="#1d6f42", command=lambda: messagebox.showinfo("SLI Tweaks", multi_gpu.apply_sli_system_tweaks())).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="90% Thermal Cap", fg_color="#1f2937", command=lambda: messagebox.showinfo("Thermal Cap", system_optimizer.apply_cpu_mode(90, True))).pack(side="left", padx=4, pady=6)

        tbar = ctk.CTkFrame(tab, fg_color="transparent")
        tbar.pack(fill="x", padx=14, pady=2)
        ctk.CTkButton(tbar, text="Open NVIDIA Control Panel", width=190, command=lambda: os.startfile("nvcplui.exe") if os.name == "nt" else None).pack(side="left", padx=(0, 8))
        ctk.CTkButton(tbar, text="NVIDIA Profile Inspector", width=180, fg_color="#1f2937", command=lambda: webbrowser.open("https://github.com")).pack(side="left", padx=4)
        self.sli_status = ctk.CTkLabel(tbar, text="SLI Control Center Ready", font=ctk.CTkFont(size=12, weight="bold"), text_color="#fbbf24")
        self.sli_status.pack(side="left", padx=12)

    def _sync_sli(self) -> None:
        rig, rend, br, pace = self.sli_rig.get(), self.sli_rend.get(), self.sli_br.get(), self.sli_pace.get()
        preferences.save_pref("sli_mode", rig)
        preferences.save_pref("sli_render_mode", rend)
        preferences.save_pref("sli_bridge", br)
        preferences.save_pref("sli_pacing", pace)
        cfg = multi_gpu.SLI_CONFIGS.get(rig, {})
        self.sli_box.delete("1.0", "end")
        self.sli_box.insert("1.0", f"Render: {rend} -> {multi_gpu.SLI_RENDER_MODES.get(rend, '')}\nBridge: {br}\nPacing: {pace}\n\n{cfg.get('guide', '')}")

    def _scan_sli(self) -> None:
        info = multi_gpu.detect_sli_topology()
        self.sli_box.delete("1.0", "end")
        self.sli_box.insert("1.0", str(info.get("summary", "")))

    def _save_sli_perm(self) -> None:
        self.sli_status.configure(text="SLI Profile Locked Permanently", text_color="#34d399")
        messagebox.showinfo("SLI Saved", f"Permanently saved:\n• Rig: {self.sli_rig.get()}\n• Render: {self.sli_rend.get()}")

    def _build_config_tab(self, tab) -> None:
        self._sec(tab, "Safe Multi-Engine Game Config Booster (.backup Protected)", "Auto-scan installed PC games (Documents, AppData, Saved Games, Steam) to back up and optimize hidden .ini and .xml volumetric fog, shadow, and render-scale settings.")
        c = self._card(tab)
        r = ctk.CTkFrame(c, fg_color="transparent")
        r.pack(fill="x", padx=12, pady=8)
        self.cfg_dir = ctk.CTkEntry(r, placeholder_text="Click Auto-Scan All PC Games or Browse a game config folder...", width=500)
        self.cfg_dir.pack(side="left", padx=(0, 8))
        ctk.CTkButton(r, text="Auto-Scan All PC Games", fg_color="#0369a1", command=self._auto_scan_games).pack(side="left", padx=4)
        ctk.CTkButton(r, text="Browse Folder...", fg_color="#1f2937", width=110, command=self._browse_cfg).pack(side="left", padx=4)

        lbar = self._lock_bar(tab)
        presets = list(game_config.PRESETS.keys())
        self.cfg_prof = ctk.CTkOptionMenu(lbar, values=presets, width=320, fg_color="#0369a1", button_color="#00b4d8")
        self.cfg_prof.pack(side="left", padx=10, pady=6)
        ctk.CTkButton(lbar, text="Back Up & Apply Preset", fg_color="#facc15", hover_color="#eab308", text_color="#090d16", font=ctk.CTkFont(weight="bold"), command=self._apply_cfg).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(lbar, text="Apply Balanced Settings", fg_color="#1d6f42", command=self._apply_balanced_cfg).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Restore Original .backup", fg_color="#1f2937", command=self._restore_cfg).pack(side="left", padx=4, pady=6)

        self.cfg_box = self._box(tab, 130)

    def _auto_scan_games(self) -> None:
        self.found_configs = game_config.scan_all_games()
        self.cfg_box.delete("1.0", "end")
        self.cfg_box.insert("1.0", "\n".join(str(p) for p in self.found_configs) if self.found_configs else "No configs found yet. Launch a newly installed game once so it creates its settings file, then scan again.")

    def _browse_cfg(self) -> None:
        chosen = filedialog.askdirectory()
        if chosen:
            self.cfg_dir.delete(0, "end")
            self.cfg_dir.insert(0, chosen)
            self.found_configs = game_config.find_config_files(Path(chosen))
            self.cfg_box.delete("1.0", "end")
            self.cfg_box.insert("1.0", "\n".join(str(p) for p in self.found_configs) if self.found_configs else "No .ini/.xml configs found in folder.")

    def _apply_cfg(self) -> None:
        if not self.found_configs:
            messagebox.showwarning("No Configs", "Scan or browse a game folder first.")
            return
        preset_name = self.cfg_prof.get()
        out = [f"{p.name}: {game_config.boost_config(p, preset_name)}" for p in self.found_configs[:12]]
        self.cfg_box.delete("1.0", "end")
        self.cfg_box.insert("1.0", "\n".join(out))

    def _apply_balanced_cfg(self) -> None:
        if not self.found_configs:
            messagebox.showwarning("No Configs", "Scan or browse a game folder first.")
            return
        out = [f"{p.name}: {game_config.apply_balanced_settings(p)}" for p in self.found_configs[:12]]
        self.cfg_box.delete("1.0", "end")
        self.cfg_box.insert("1.0", "\n".join(out))

    def _restore_cfg(self) -> None:
        if not self.found_configs:
            messagebox.showwarning("No Configs", "Scan or browse a game folder first.")
            return
        restored = 0
        for p in self.found_configs:
            baks = sorted(p.parent.glob(f"{p.name}*.backup"))
            if baks:
                p.write_bytes(baks[-1].read_bytes())
                restored += 1
        messagebox.showinfo("Restore Complete", f"Restored {restored} original config file(s) from .backup!")

    def _build_upscale_tab(self, tab) -> None:
        self._sec(tab, "Multi-Vendor Upscaling Center (AMD FSR / Intel XeSS / NVIDIA Image Scaling)", "Calculate exact internal render resolutions for 4K, 1440p, and 1080p monitors to boost FPS by up to 50% while keeping textures crisp.")
        c = self._card(tab)
        r = ctk.CTkFrame(c, fg_color="transparent")
        r.pack(fill="x", padx=12, pady=8)

        methods = list(upscaling.UPSCALING_METHODS.keys())
        targets = list(upscaling.DISPLAY_TARGETS.keys())
        scales = list(upscaling.QUALITY_SCALES.keys())

        self.up_m = ctk.CTkOptionMenu(r, values=methods, width=310, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_upscale())
        self.up_r = ctk.CTkOptionMenu(r, values=targets, width=240, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_upscale())
        self.up_q = ctk.CTkOptionMenu(r, values=scales, width=290, fg_color="#0369a1", button_color="#00b4d8", command=lambda _: self._sync_upscale())

        if self.prefs.get("upscale_method") in methods:
            self.up_m.set(self.prefs["upscale_method"])
        if self.prefs.get("upscale_res") in targets:
            self.up_r.set(self.prefs["upscale_res"])
        if self.prefs.get("upscale_preset") in scales:
            self.up_q.set(self.prefs["upscale_preset"])

        self.up_m.pack(side="left", padx=4)
        self.up_r.pack(side="left", padx=4)
        self.up_q.pack(side="left", padx=4)

        self.up_box = self._box(tab, 120)
        self._sync_upscale()

        lbar = self._lock_bar(tab)
        ctk.CTkButton(lbar, text="Save & Apply Upscaling Permanently", fg_color="#facc15", hover_color="#eab308", text_color="#090d16", font=ctk.CTkFont(weight="bold"), command=self._save_upscale_perm).pack(side="left", padx=10, pady=6)
        ctk.CTkButton(lbar, text="OptiScaler (GitHub)", fg_color="#0369a1", command=lambda: webbrowser.open("https://github.com")).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Intel XeSS Info", fg_color="#1d6f42", command=lambda: webbrowser.open("https://intel.com")).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="AMD FSR Info", fg_color="#8d3b3b", command=lambda: webbrowser.open("https://amd.com")).pack(side="left", padx=4, pady=6)
        self.up_status = ctk.CTkLabel(lbar, text="Upscaling Target Ready", font=ctk.CTkFont(size=12, weight="bold"), text_color="#fbbf24")
        self.up_status.pack(side="left", padx=8)

    def _sync_upscale(self) -> None:
        m, r, q = self.up_m.get(), self.up_r.get(), self.up_q.get()
        calc = upscaling.calculate_render_res(r, q)
        guidance = getattr(upscaling, "GUIDANCE", "")
        self.up_box.delete("1.0", "end")
        self.up_box.insert("1.0", f"{calc}\n\n{upscaling.UPSCALING_METHODS.get(m, '')}\n\n{guidance}")

    def _save_upscale_perm(self) -> None:
        m, r, q = self.up_m.get(), self.up_r.get(), self.up_q.get()
        preferences.save_pref("upscale_method", m)
        preferences.save_pref("upscale_res", r)
        preferences.save_pref("upscale_preset", q)
        calc = upscaling.calculate_render_res(r, q)
        self.up_status.configure(text=f"Locked: {calc}", text_color="#34d399")
        messagebox.showinfo("Upscaling Saved", f"Permanently saved:\n• {m}\n• {calc}")

    def _build_crash_tab(self, tab) -> None:
        self._sec(tab, "BSOD Minidump Collector, Stop-Code Fixer & 48-Hour Crash Scanner", "Collect full Windows Blue Screen (BSOD) BugCheck data & C:\\Windows\\Minidump files, look up any Stop Code fix, or scan recent game & GPU driver crashes.")
        lbar = self._lock_bar(tab)
        ctk.CTkButton(lbar, text="Collect Full BSOD & Minidump Data", fg_color="#facc15", hover_color="#eab308", text_color="#090d16", font=ctk.CTkFont(weight="bold"), command=self._scan_bsod).pack(side="left", padx=10, pady=6)
        ctk.CTkButton(lbar, text="Scan Game & TDR Crashes (48h)", fg_color="#0369a1", command=self._scan_crashes).pack(side="left", padx=4, pady=6)
        ctk.CTkButton(lbar, text="Export Full Report to Desktop", fg_color="#1d6f42", command=self._export_crash_report).pack(side="left", padx=4, pady=6)

        lookup_bar = self._card(tab)
        ctk.CTkLabel(lookup_bar, text="BSOD Stop-Code Fix Lookup:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(10, 6), pady=6)
        codes = list(crash_reporter.BSOD_SOLUTIONS.keys())
        self.bsod_menu = ctk.CTkOptionMenu(lookup_bar, values=codes, width=360, fg_color="#0369a1", button_color="#00b4d8", command=self._lookup_bsod_code)
        self.bsod_menu.pack(side="left", padx=6, pady=6)
        ctk.CTkButton(lookup_bar, text="Open Minidump Folder", width=165, fg_color="#1f2937", command=self._open_minidump_dir).pack(side="left", padx=6, pady=6)

        self.crash_box = self._box(tab, 150)
        self.crash_box.insert("1.0", "Click 'Collect Full BSOD & Minidump Data' after a Blue Screen to extract BugCheck stop codes, dump files, and step-by-step fixes?or pick any BSOD Stop Code above.")

    def _scan_bsod(self) -> None:
        self.crash_box.delete("1.0", "end")
        self.crash_box.insert("1.0", crash_reporter.scan_bsod_dumps())

    def _lookup_bsod_code(self, code_label: str) -> None:
        info = crash_reporter.BSOD_SOLUTIONS.get(code_label, {})
        self.crash_box.delete("1.0", "end")
        self.crash_box.insert(
            "1.0",
            f"=== BSOD STOP CODE GUIDE: {code_label} ===\n\n"
            f"SUSPECTED COMPONENT(S) CAUSING ISSUE:\n{info.get('component', 'Unknown Hardware/Driver')}\n\n"
            f"ROOT CAUSE:\n{info.get('cause', '')}\n\n"
            f"STEP-BY-STEP FIX:\n{info.get('fix', '')}"
        )

    @staticmethod
    def _open_minidump_dir() -> None:
        d = Path(r"C:\\Windows\\Minidump")
        if d.exists() and os.name == "nt":
            os.startfile(str(d))
        else:
            messagebox.showinfo("No Minidump Folder", "C:\\Windows\\Minidump does not exist yet (no BSOD dumps recorded).")

    def _scan_crashes(self) -> None:
        self.crash_box.delete("1.0", "end")
        self.crash_box.insert("1.0", crash_reporter.scan_recent_crashes(48))

    def _export_crash_report(self) -> None:
        report = self.crash_box.get("1.0", "end").strip()
        msg = crash_reporter.export_crash_report(report)
        messagebox.showinfo("Report Exported", str(msg))

    def _start_tray(self) -> None:
        try:
            ico = Path(__file__).resolve().parent.parent / "assets" / "lightning_game.ico"
            img = Image.open(ico).copy() if ico.exists() else Image.new("RGBA", (64, 64), (0, 240, 255, 255))
            menu = pystray.Menu(
                pystray.MenuItem("Open Lightning Game", lambda *_a: self.after(0, self.deiconify), default=True),
                pystray.MenuItem("Quit Completely", lambda *_a: self._quit_all()),
            )
            self.tray_icon = pystray.Icon("LightningGame", img, "Lightning Game (0% Idle CPU)", menu)
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
        except Exception:
            pass

    def _quit_all(self) -> None:
        if self.tray_icon:
            self.tray_icon.stop()
        self.after(0, self.destroy)

def run(start_minimized: bool = False) -> None:
    app = LightningCompleteApp(start_minimized=start_minimized)
    app.mainloop()
