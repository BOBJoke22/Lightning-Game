"""Advanced SLI, NVLink & CrossFire auto-detection, registry checks, and multi-GPU tuning."""

from __future__ import annotations

import os
import subprocess

SLI_CONFIGS: dict[str, dict[str, str]] = {
    "Single GPU (Standard / No SLI)": {
        "api_mode": "All DirectX 11 / DirectX 12 / Vulkan Games",
        "rec_cpu_cap": "99% (Cool Gaming)",
        "guide": (
            "[SINGLE-GPU CONFIGURATION DETECTED / ACTIVE]\n"
            "- Optimal for all modern DirectX 12 and Vulkan games with zero multi-GPU frame-time jitter.\n"
            "- Keep Hardware-Accelerated GPU Scheduling (HAGS) ON and NVIDIA Low Latency Mode = On."
        ),
    },
    "2-Way NVIDIA SLI — Desktop Tower (GTX 10-Series / 900-Series)": {
        "api_mode": "DirectX 11 (AFR2 Scaling) / DirectX 12 (Single-GPU Anti-Stutter)",
        "rec_cpu_cap": "95% (Thermal & PSU Balance)",
        "guide": (
            "[2-WAY NVIDIA SLI — DESKTOP TOWER]\n"
            "- IMPORTANT WINDOWS RULE: Windows disables legacy SLI when HAGS is ON. Turn HAGS OFF in Windows Graphics Settings when using DX11 SLI!\n"
            "- NVIDIA Control Panel -> Configure SLI, Surround, PhysX -> Select 'Maximize 3D performance'.\n"
            "- Click 'Apply PCIe, TDR & MPO Anti-Flicker Tweaks' below to disable Windows MPO flicker and lock PCIe lanes."
        ),
    },
    "3-Way / 4-Way NVIDIA SLI — Enthusiast Tower (DX11 Legacy)": {
        "api_mode": "DirectX 11 / DX9 Classic Titles & Benchmarks",
        "rec_cpu_cap": "90% (Extreme Multi-GPU Wattage Protection)",
        "guide": (
            "[3-WAY / 4-WAY NVIDIA SLI — ENTHUSIAST TOWER]\n"
            "- Turn Windows HAGS OFF so NVIDIA drivers allow 3-Way/4-Way SLI bridge initialization.\n"
            "- Extreme Power & Heat: 3-4 GPUs draw 600W-1000W+ combined; lock CPU to 90% Performance Mode.\n"
            "- Use AFR2 in classic DX11 titles and Single-GPU in DX12."
        ),
    },
    "2-Way NVIDIA NVLink — Desktop Tower (RTX 2080 Ti / RTX 3090)": {
        "api_mode": "DX12 Explicit mGPU / Vulkan / DX11 / AI & Render Workloads",
        "rec_cpu_cap": "95% (High-Wattage Chassis)",
        "guide": (
            "[2-WAY NVIDIA NVLINK BRIDGE (RTX 2080 Ti / 3090)]\n"
            "- Note: NVIDIA ended GeForce SLI driver support after RTX 20-series (RTX 3090 only supports Explicit mGPU games like RDR2 Vulkan & Shadow of the Tomb Raider).\n"
            "- For DX11 SLI on RTX 2080 Ti, turn Windows HAGS OFF. For standard DX12 games, switch Render Mode to 'Single-GPU'."
        ),
    },
    "Dual-GPU SLI Gaming Laptop (MSI GT83VR / GT75VR Titan / Alienware 18)": {
        "api_mode": "Mobile Dual-MXM SLI (Thermal-Balanced AFR2 / Single-GPU)",
        "rec_cpu_cap": "90% (Mandatory Laptop Chassis Thermal Cap)",
        "guide": (
            "[DUAL-GPU SLI GAMING LAPTOP PROFILE]\n"
            "- Turn Windows HAGS OFF when enabling SLI in NVIDIA Control Panel, and ensure both AC power bricks are connected.\n"
            "- Step 1: Click '90% Thermal Cap' and turn Cooler Boost fans to MAX.\n"
            "- Step 2: Use 'Force AFR2' in supported DX11 games, and 'Single-GPU' or 'Dedicated GPU #2 PhysX' in DX12 games."
        ),
    },
    "AMD CrossFire / DirectX 12 Explicit mGPU": {
        "api_mode": "AMD Radeon Dual-GPU (DX11 AFR / DX12 mGPU)",
        "rec_cpu_cap": "95% (Thermal Headroom)",
        "guide": (
            "[AMD CROSSFIRE / MULTI-GPU PROFILE]\n"
            "- Open AMD Software: Adrenalin Edition -> Gaming -> Global Graphics -> Advanced -> AMD CrossFire = Enabled.\n"
            "- Keep PCIe Link State Power Management OFF so the secondary Radeon GPU stays awake at full PCIe lanes."
        ),
    },
}

SLI_RENDER_MODES: dict[str, str] = {
    "Auto-Recommended (Driver Default per Game)": "Uses NVIDIA/AMD built-in driver profiles automatically.",
    "Force Alternate Frame Rendering 2 (AFR2 — Max DX11 FPS)": "Best scaling (+40% to +80% FPS) for DirectX 11 games. Set in NVIDIA Control Panel -> SLI Rendering Mode = Force AFR2.",
    "Force Alternate Frame Rendering 1 (AFR1 — Alternate Sync)": "Use if AFR2 causes water/shadow flickering in older DX9/DX11 titles.",
    "Single-GPU Mode (DX12 / Vulkan Anti-Stutter Lock)": "Forces rendering onto GPU #1 only—eliminates micro-stutter and crashes in modern DX12 games.",
    "GPU #1 Render + GPU #2 Dedicated PhysX Offload": "Pins 100% of graphics rendering to GPU #1 while offloading all NVIDIA PhysX physics calculations to GPU #2.",
}

SLI_BRIDGES: dict[str, str] = {
    "None (Single Discrete GPU — No Bridge Needed)": "Single discrete GPU detected; full x16 PCIe bandwidth dedicated to one card.",
    "NVIDIA HB (High-Bandwidth) Bridge (Dual-Link Pascal)": "650 MHz dual-link bridge required for 1440p 144Hz+ and 4K 60Hz+ SLI on GTX 1070 / 1080 / 1080 Ti.",
    "NVIDIA NVLink Bridge (50GB/s – 100GB/s Turing/Ampere)": "Ultra-high-bandwidth interconnect for RTX 2080 / 2080 Ti / 3090 Explicit mGPU and workstation VRAM pooling.",
    "Laptop Internal MXM / PCIe SLI Interconnect": "Internal motherboard SLI bridge used in dual-GPU titan gaming laptops (keep PCIe ASPM OFF).",
    "Standard Legacy Ribbon Bridge (400 MHz Single-Link)": "Legacy single-link bridge—fine for 1080p 60Hz, but bottlenecks 1440p/4K high-refresh SLI.",
    "Bridgeless / PCIe XDMA (AMD CrossFire / DX12 mGPU)": "Uses motherboard PCIe Gen3/Gen4 x8+x8 lanes directly without an external top bridge.",
}

SLI_FRAME_PACING: dict[str, str] = {
    "SLI Smooth Frame Pacing + Fast Sync (Lowest Stutter)": "Evens out frame delivery between GPU #1 and GPU #2 while eliminating screen tearing without V-Sync input lag.",
    "G-SYNC + SLI Synchronized (Variable Refresh)": "Enable 'G-SYNC for windowed and full screen mode' in NVIDIA Control Panel alongside Maximize 3D Performance.",
    "Ultra-Low Latency / Single-GPU Competitive": "Best for DX12 esports titles running on GPU #1 with Maximum Pre-Rendered Frames = 1.",
    "Uncapped Max Framerate (Benchmark / Stress Test)": "Disables V-Sync and frame limiters to measure peak dual-GPU scaling.",
}

def _check_nvidia_sli_registry() -> str:
    if os.name != "nt":
        return "N/A"
    import winreg
    paths = [
        r"SYSTEM\CurrentControlSet\Services\nvlddmkm\Global\NVTweak",
        r"SOFTWARE\NVIDIA Corporation\Global\NVTweak",
    ]
    for path in paths:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                for val_name in ("SLI", "SliMode", "D3D_SLI_MODE"):
                    try:
                        val, _ = winreg.QueryValueEx(key, val_name)
                        if int(val) > 0:
                            return f"Enabled in Driver Registry ({val_name}={val})"
                    except FileNotFoundError:
                        pass
        except OSError:
            pass
    return "Not Active (Single-GPU Mode)"

def detect_sli_topology() -> dict[str, object]:
    nv_gpus: list[str] = []
    all_adapters: list[str] = []
    if os.name != "nt":
        return {"has_sli": False, "summary": "Non-Windows OS", "rec_rig": "Single GPU (Standard / No SLI)", "rec_bridge": "None (Single Discrete GPU — No Bridge Needed)"}

    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    try:
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,name,memory.total,temperature.gpu,pcie.link.gen.current,pcie.link.width.current", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=1.5, creationflags=flags
        )
        if res.returncode == 0 and res.stdout.strip():
            for line in res.stdout.strip().splitlines():
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 6:
                    nv_gpus.append(f"GPU #{parts[0]}: {parts[1]} ({parts[2]} • {parts[3]}°C • PCIe Gen{parts[4]} x{parts[5]})")
    except Exception:
        pass

    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"],
            capture_output=True, text=True, timeout=2.0, creationflags=flags
        )
        if res.returncode == 0 and res.stdout.strip():
            all_adapters = [line.strip() for line in res.stdout.strip().splitlines() if line.strip()]
    except Exception:
        pass

    reg_sli = _check_nvidia_sli_registry()
    discrete_non_igpu = [a for a in all_adapters if not any(ig in a.lower() for ig in ("intel(r) uhd", "intel(r) iris", "intel(r) hd", "radeon(tm) graphics", "microsoft basic"))]

    if len(nv_gpus) >= 2:
        joined = " | ".join(nv_gpus)
        is_rtx = any("rtx 20" in g.lower() or "rtx 3090" in g.lower() for g in nv_gpus)
        rec_rig = (
            "2-Way NVIDIA NVLink — Desktop Tower (RTX 2080 Ti / RTX 3090)"
            if is_rtx else
            ("3-Way / 4-Way NVIDIA SLI — Enthusiast Tower (DX11 Legacy)" if len(nv_gpus) >= 3 else "2-Way NVIDIA SLI — Desktop Tower (GTX 10-Series / 900-Series)")
        )
        rec_bridge = "NVIDIA NVLink Bridge (50GB/s – 100GB/s Turing/Ampere)" if is_rtx else "NVIDIA HB (High-Bandwidth) Bridge (Dual-Link Pascal)"
        return {
            "has_sli": True,
            "summary": f"SLI / MULTI-GPU DETECTED ({len(nv_gpus)} NVIDIA GPUs) • Driver SLI: {reg_sli}\n{joined}",
            "rec_rig": rec_rig,
            "rec_bridge": rec_bridge,
        }

    if len(discrete_non_igpu) >= 2 and any("radeon" in d.lower() for d in discrete_non_igpu):
        return {
            "has_sli": True,
            "summary": f"MULTI-GPU / CROSSFIRE DETECTED ({len(discrete_non_igpu)} GPUs): " + " | ".join(discrete_non_igpu),
            "rec_rig": "AMD CrossFire / DirectX 12 Explicit mGPU",
            "rec_bridge": "Bridgeless / PCIe XDMA (AMD CrossFire / DX12 mGPU)",
        }

    primary = nv_gpus[0] if nv_gpus else (discrete_non_igpu[0] if discrete_non_igpu else (all_adapters[0] if all_adapters else "Primary GPU"))
    igpu_note = " (+ Integrated Graphics)" if len(all_adapters) > 1 and len(discrete_non_igpu) <= 1 else ""
    return {
        "has_sli": False,
        "summary": f"NO SLI DETECTED (Single Discrete GPU{igpu_note}) • Driver SLI: {reg_sli}\nActive: {primary}",
        "rec_rig": "Single GPU (Standard / No SLI)",
        "rec_bridge": "None (Single Discrete GPU — No Bridge Needed)",
    }

def apply_sli_system_tweaks() -> str:
    if os.name != "nt":
        return "Windows only."
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    results: list[str] = []

    try:
        subprocess.run(
            ["powercfg", "/setacvalueindex", "SCHEME_CURRENT", "501a4d13-42af-4429-9fd1-a8218c268e20", "ee12f906-d277-404b-b6da-e5fa1a576df5", "0"],
            capture_output=True, text=True, timeout=2.0, creationflags=flags
        )
        subprocess.run(["powercfg", "/setactive", "SCHEME_CURRENT"], capture_output=True, text=True, timeout=2.0, creationflags=flags)
        results.append("1. PCIe Link State Power Management: OFF (Full PCIe Lanes Locked)")
    except Exception:
        results.append("1. PCIe Link State: Skipped")

    try:
        import winreg
        with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers") as key:
            winreg.SetValueEx(key, "TdrDelay", 0, winreg.REG_DWORD, 8)
        results.append("2. GPU TDR Driver Timeout: Extended to 8s (Anti-Crash Lock)")
    except PermissionError:
        results.append("2. GPU TDR Timeout: Run as Administrator to write HKLM TdrDelay=8")
    except Exception as exc:
        results.append(f"2. GPU TDR Timeout: {exc}")

    try:
        import winreg
        with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\Dwm") as key:
            winreg.SetValueEx(key, "OverlayTestMode", 0, winreg.REG_DWORD, 5)
        results.append("3. Windows MPO (Multi-Plane Overlay): Disabled (Stops SLI Black-Screen Flicker)")
    except PermissionError:
        results.append("3. Windows MPO Anti-Flicker: Run as Administrator to write Dwm OverlayTestMode=5")
    except Exception as exc:
        results.append(f"3. Windows MPO: {exc}")

    return "\n".join(results)
