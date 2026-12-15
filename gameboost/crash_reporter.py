"""Comprehensive 30-Code BSOD Stop-Code database, Component Culprit detector & Minidump collector."""

from __future__ import annotations

import datetime
import os
import subprocess
from pathlib import Path

DRIVER_CULPRITS: dict[str, str] = {
    "nvlddmkm.sys": "NVIDIA GPU / Display Driver (TDR Timeout, Overclock, or Driver Corruption)",
    "amdkmdag.sys": "AMD Radeon GPU / Adrenalin Display Driver",
    "igdkmd64.sys": "Intel Integrated / Arc Graphics Driver",
    "igdkmdn64.sys": "Intel Xe / Arc Graphics Driver",
    "dxgkrnl.sys": "DirectX Graphics Kernel / GPU Hardware Scheduler (HAGS)",
    "dxgmms2.sys": "DirectX Video Memory Manager (GPU VRAM / Pagefile)",
    "ntoskrnl.exe": "Windows NT Kernel (Often triggered by RAM instability, CPU undervolt, or 3rd-party drivers)",
    "win32kfull.sys": "Windows Graphics / Window Manager Subsystem",
    "win32kbase.sys": "Windows Desktop Window Manager / Multi-Plane Overlay (MPO)",
    "stornvme.sys": "NVMe SSD Storage Controller / PCIe M.2 Link",
    "storport.sys": "Windows Storage Port Driver (SSD / SATA / RAID Controller)",
    "iaStorAVC.sys": "Intel Rapid Storage Technology (RST) RAID/NVMe Driver",
    "ndis.sys": "Network Adapter / Wi-Fi / Ethernet Kernel Driver",
    "Netwtw": "Intel Wi-Fi Wireless Adapter Driver",
    "rtwlanu.sys": "Realtek Wi-Fi / Ethernet Network Driver",
    "e2f68.sys": "Killer / Intel Ethernet Gaming LAN Driver",
    "RTKVHD64.sys": "Realtek High-Definition Audio Driver",
    "USBXHCI.SYS": "USB 3.0 / 3.1 xHCI Host Controller or Peripheral",
    "vgc.sys": "Riot Vanguard Kernel Anti-Cheat",
    "vgk.sys": "Riot Vanguard Kernel Anti-Cheat Driver",
    "EasyAntiCheat": "Easy Anti-Cheat (EAC) Kernel Module",
    "BEDaisy.sys": "BattlEye Kernel Anti-Cheat Driver",
    "acpi.sys": "Motherboard BIOS / ACPI Power Management",
    "GenuineIntel.sys": "Intel Processor Power / Microcode Driver",
    "amdppm.sys": "AMD Ryzen Processor Power Management Driver",
}

BSOD_SOLUTIONS: dict[str, dict[str, str]] = {
    "0x00000116 (VIDEO_TDR_FAILURE)": {
        "component": "GPU / Display Driver (nvlddmkm.sys / amdkmdag.sys / PCIe Slot)",
        "cause": "The GPU stopped responding to display driver commands and Windows failed to reset it within the 2-second TDR limit.",
        "fix": "1. Click 'Apply PCIe, TDR & MPO Tweaks' on the SLI & Multi-GPU tab to extend TdrDelay to 8s.\n2. Reset GPU core/memory overclocks or set AC GPU Power to 90%.\n3. Clean-reinstall GPU drivers using DDU (Display Driver Uninstaller) in Safe Mode.",
    },
    "0x00000119 (VIDEO_SCHEDULER_INTERNAL_ERROR)": {
        "component": "GPU Scheduler / DirectX Graphics Kernel (dxgmms2.sys) / VRAM",
        "cause": "Fatal violation in the GPU video scheduler—often caused by HAGS bugs, corrupted shader cache, or unstable GPU VRAM.",
        "fix": "1. Toggle Hardware-Accelerated GPU Scheduling (HAGS) OFF in Windows Graphics Settings.\n2. Clear DirectX Shader Cache via Windows Disk Cleanup.\n3. Reinstall GPU drivers cleanly with DDU.",
    },
    "0x00000113 (VIDEO_DXGKRNL_FATAL_ERROR)": {
        "component": "Hybrid Graphics (Optimus iGPU + dGPU Switch) / DirectX Kernel",
        "cause": "Failure during discrete GPU wake/sleep handoff on gaming laptops or corrupted DirectX runtime.",
        "fix": "1. Disable PCIe Link State Power Management (SLI & Multi-GPU tab -> Apply PCIe Tweaks).\n2. Update both Intel/AMD integrated graphics and NVIDIA/AMD discrete GPU drivers.",
    },
    "0x00000124 (WHEA_UNCORRECTABLE_ERROR)": {
        "component": "CPU Hardware / VRM Voltage / Thermal Throttling / PCIe Bus",
        "cause": "Hardware-level Machine Check Exception—caused by CPU overheating (98°C+), unstable undervolt/overclock, or failing CPU/PCIe hardware.",
        "fix": "1. Open 'CPU Tuning' -> lock 'Cool Gaming (99% Cap + Unpark)' or 'Ultra-Cool (95% Cap)'.\n2. Reduce aggressive CPU undervolt offsets (+15mV to +25mV) in ThrottleStop/XTU.\n3. Max out laptop Cooler Boost fans and clean dust from vents.",
    },
    "0x00000101 (CLOCK_WATCHDOG_TIMEOUT)": {
        "component": "CPU Multi-Core Synchronization / Vcore Instability",
        "cause": "A secondary CPU core stopped processing interrupts—classic sign of insufficient CPU core voltage or extreme thermal lockup.",
        "fix": "1. Remove any manual CPU undervolt or all-core overclock.\n2. Lock CPU to 'Cool Gaming (99% Cap + Unpark)' so all cores stay awake at safe voltage.\n3. Update motherboard BIOS.",
    },
    "0x0000009C (MACHINE_CHECK_EXCEPTION)": {
        "component": "CPU Internal Cache / Motherboard VRM / Power Supply",
        "cause": "Unrecoverable hardware error reported directly by the CPU.",
        "fix": "1. Reset BIOS to Optimized Defaults and disable manual CPU overclocking.\n2. Check CPU temperatures and power brick / PSU stability.",
    },
    "0x0000001A (MEMORY_MANAGEMENT)": {
        "component": "System RAM Sticks / Memory Controller (IMC) / XMP Profile",
        "cause": "Severe memory management corruption—caused by faulty RAM, unstable XMP/DOCP frequency, or corrupted Windows pagefile.",
        "fix": "1. Click 'Clear Standby RAM' on Power & Profiles.\n2. Run Windows Memory Diagnostic (Win+R -> mdsched.exe) or MemTest86.\n3. Lower RAM XMP speed one step in BIOS (e.g., 3600MHz -> 3200MHz).",
    },
    "0x00000050 (PAGE_FAULT_IN_NONPAGED_AREA)": {
        "component": "System RAM / GPU VRAM / Pagefile / Antivirus Driver",
        "cause": "Invalid system memory reference—commonly triggered by faulty RAM, unstable VRAM overclock, or corrupted NTFS volume.",
        "fix": "1. Run 'chkdsk C: /f' and 'sfc /scannow' in Admin Command Prompt.\n2. Test RAM with mdsched.exe and reset GPU memory clocks to stock.",
    },
    "0x0000007E (SYSTEM_THREAD_EXCEPTION_NOT_HANDLED)": {
        "component": "Kernel Device Driver (GPU / Audio / Chipset) / System RAM",
        "cause": "A kernel-mode system thread generated an unhandled exception.",
        "fix": "1. Update GPU, chipset, and audio drivers.\n2. Check C:\\Windows\\Minidump to identify the exact faulting .sys driver.",
    },
    "0x0000003B (SYSTEM_SERVICE_EXCEPTION)": {
        "component": "Windows System Files / GPU Driver / Kernel Anti-Cheat",
        "cause": "An exception occurred while transitioning from user-mode game code to privileged kernel-mode routines.",
        "fix": "1. Run Admin Command Prompt: DISM /Online /Cleanup-Image /RestoreHealth\n2. Then run: sfc /scannow\n3. Reinstall game anti-cheat (EAC / BattlEye / Vanguard) and GPU drivers.",
    },
    "0x000000D1 (DRIVER_IRQL_NOT_LESS_OR_EQUAL)": {
        "component": "Network (Wi-Fi/LAN) / Audio / Storage / GPU Kernel Driver",
        "cause": "A kernel driver attempted to access pageable memory at too high an Interrupt Request Level (IRQL).",
        "fix": "1. Update Killer / Intel / Realtek Wi-Fi & Ethernet drivers.\n2. Update GPU and Realtek Audio drivers.",
    },
    "0x0000000A (IRQL_NOT_LESS_OR_EQUAL)": {
        "component": "System RAM / Overclocked CPU / Unsigned Kernel Driver",
        "cause": "Windows kernel or driver accessed an invalid memory address at elevated IRQL.",
        "fix": "1. Test RAM stability with mdsched.exe and restore stock CPU/RAM clocks.\n2. Run 'sfc /scannow' as Administrator.",
    },
    "0x00000133 (DPC_WATCHDOG_VIOLATION)": {
        "component": "NVMe SSD / Storage Controller (stornvme.sys) / GPU Driver",
        "cause": "A Deferred Procedure Call (DPC) took longer than allowed, stalling the CPU—often an SSD firmware or GPU driver hang.",
        "fix": "1. Update NVMe SSD firmware and Intel RST / AMD Chipset drivers.\n2. Disable PCIe Link State Power Management (SLI & Multi-GPU tab -> Apply PCIe Tweaks).",
    },
    "0x0000009F (DRIVER_POWER_STATE_FAILURE)": {
        "component": "Discrete GPU / PCIe Bus / Wi-Fi Adapter Power State",
        "cause": "A hardware driver failed to complete a sleep/wake power transition within the timeout window.",
        "fix": "1. Turn OFF PCIe Link State Power Management (SLI & Multi-GPU tab).\n2. Disable Windows Fast Startup in Control Panel -> Power Options.",
    },
    "0x0000007A (KERNEL_DATA_INPAGE_ERROR)": {
        "component": "Boot SSD / Hard Drive / SATA or M.2 Connection / RAM",
        "cause": "Requested kernel data could not be read from the pagefile on disk into RAM.",
        "fix": "1. Check SSD health (CrystalDiskInfo) and re-seat M.2/SATA drive cables.\n2. Run 'chkdsk C: /r' as Administrator.",
    },
}

BSOD_SOLUTIONS.update({
    "0x000000EF (CRITICAL_PROCESS_DIED)": {
        "component": "Windows Core OS Process / Corrupted System Drive / Malware",
        "cause": "A critical Windows system process terminated unexpectedly.",
        "fix": "1. Run 'DISM /Online /Cleanup-Image /RestoreHealth' followed by 'sfc /scannow'.\n2. Verify boot SSD health and free disk space.",
    },
    "0x000000F4 (CRITICAL_OBJECT_TERMINATION)": {
        "component": "Boot SSD / Storage Controller / Windows Core Service",
        "cause": "A critical system object or drive disconnected abruptly.",
        "fix": "1. Check M.2 NVMe / SATA drive connection and update storage drivers.\n2. Run 'chkdsk C: /f'.",
    },
    "0x00000024 (NTFS_FILE_SYSTEM)": {
        "component": "SSD / Hard Drive NTFS Partition / Storage Driver",
        "cause": "Corruption in the NTFS file system driver (ntfs.sys) or failing drive sectors.",
        "fix": "1. Run 'chkdsk C: /f /r' in Administrator Command Prompt and reboot.",
    },
    "0x00000139 (KERNEL_SECURITY_CHECK_FAILURE)": {
        "component": "Kernel Anti-Cheat / Outdated Driver / Corrupted RAM",
        "cause": "Windows kernel detected corruption of a critical data structure (stack cookie / list corruption).",
        "fix": "1. Repair/reinstall kernel anti-cheat (Vanguard, EAC, BattlEye) and update GPU/chipset drivers.\n2. Run 'sfc /scannow' and test RAM.",
    },
    "0x00000109 (CRITICAL_STRUCTURE_CORRUPTION)": {
        "component": "Third-Party Kernel Driver / Anti-Cheat / Faulty RAM",
        "cause": "Critical kernel code or read-only data was modified by a buggy driver or bad memory bit.",
        "fix": "1. Uninstall recently added hardware utilities or RGB software.\n2. Test RAM with mdsched.exe.",
    },
    "0x000000C2 (BAD_POOL_CALLER)": {
        "component": "Kernel Pool Memory / Audio, Network, or RGB Driver",
        "cause": "A driver made an invalid kernel pool allocation/free request.",
        "fix": "1. Update audio, network, and peripheral drivers.\n2. Run 'sfc /scannow'.",
    },
    "0x00000019 (BAD_POOL_HEADER)": {
        "component": "System RAM / Corrupted Driver Pool",
        "cause": "Kernel memory pool header was overwritten—caused by faulty RAM or a buggy driver.",
        "fix": "1. Run Windows Memory Diagnostic (mdsched.exe).\n2. Update all motherboard and GPU drivers.",
    },
    "0x000000BE (ATTEMPTED_WRITE_TO_READONLY_MEMORY)": {
        "component": "Faulty Device Driver / Firmware / RAM",
        "cause": "A driver attempted to write to a read-only segment of kernel memory.",
        "fix": "1. Update GPU, chipset, and network drivers.\n2. Check for motherboard BIOS updates.",
    },
    "0x000000FC (ATTEMPTED_EXECUTE_OF_NOEXECUTE_MEMORY)": {
        "component": "Outdated Kernel Driver / DEP Violation / RAM",
        "cause": "A driver tried to execute code from non-executable memory.",
        "fix": "1. Update all device drivers and Windows updates.\n2. Run 'sfc /scannow'.",
    },
    "0x000000D5 (DRIVER_PAGE_FAULT_IN_FREED_SPECIAL_POOL)": {
        "component": "Buggy Third-Party Driver (Use-After-Free)",
        "cause": "A driver accessed memory after freeing it.",
        "fix": "1. Identify the driver in C:\\Windows\\Minidump and update or uninstall it.",
    },
    "0x000000FE (BUGCODE_USB_DRIVER)": {
        "component": "USB Controller / Gaming Headset, Controller, or Hub",
        "cause": "Fatal error inside the Windows USB driver stack.",
        "fix": "1. Unplug faulty USB hubs/dongles and move high-power devices to rear motherboard USB ports.\n2. Update motherboard chipset USB drivers.",
    },
    "0x0000004E (PFN_LIST_CORRUPT)": {
        "component": "System RAM / Page Frame Number Database / SSD",
        "cause": "The Windows memory Page Frame Number (PFN) list became corrupted.",
        "fix": "1. Run Windows Memory Diagnostic (mdsched.exe) or MemTest86—usually indicates a failing RAM module.",
    },
    "0x0000001E (KMODE_EXCEPTION_NOT_HANDLED)": {
        "component": "Kernel Driver (GPU / Network / Anti-Cheat) / BIOS",
        "cause": "A kernel-mode program generated an exception that the error handler did not catch.",
        "fix": "1. Boot into Safe Mode if looping and clean-reinstall GPU drivers with DDU.\n2. Run 'sfc /scannow' and update BIOS.",
    },
    "0x0000007B (INACCESSIBLE_BOOT_DEVICE)": {
        "component": "Boot SSD / NVMe RAID / AHCI BIOS Mode",
        "cause": "Windows lost access to the system boot partition during startup.",
        "fix": "1. Check BIOS SATA/NVMe controller mode (AHCI vs. Intel RST/VMD).\n2. Reseat the boot M.2 SSD.",
    },
    "0x00000041 (KERNEL_POWER_UNEXPECTED_SHUTDOWN)": {
        "component": "PSU / Laptop Power Brick / Battery / VRM Overheating",
        "cause": "Sudden loss of electrical power or instant thermal emergency cutoff without a clean Windows shutdown.",
        "fix": "1. Check AC power brick connections (especially dual-brick SLI laptops) and wall outlet.\n2. Cap CPU to 95%–99% on CPU Tuning to prevent 100°C thermal emergency shutdowns.",
    },
})

def _identify_culprit_components(raw_text: str) -> str:
    lower = raw_text.lower()
    found = list()
    for drv, desc in DRIVER_CULPRITS.items():
        if drv.lower() in lower:
            found.append(f"• {drv}  --->  {desc}")
    if found:
        return "=== DETECTED FAULTING DRIVER / COMPONENT ===\n" + "\n".join(found)
    return "=== DETECTED FAULTING DRIVER / COMPONENT ===\n• No explicit .sys filename in summary text (check C:\\Windows\\Minidump with BlueScreenView/WinDbg for exact driver)."

def _match_bsod_fix(raw_text: str) -> str:
    upper = raw_text.upper()
    matched = list()
    for code_label, info in BSOD_SOLUTIONS.items():
        hex_code = code_label.split(" ")[0].upper()
        short_hex = hex_code.replace("0X00000", "0X")
        name_tag = code_label.split("(")[1].rstrip(")").upper()
        if hex_code in upper or short_hex in upper or name_tag in upper:
            matched.append(
                f"=== MATCHED BSOD: {code_label} ===\n"
                f"Suspected Component(s): {info['component']}\n"
                f"Root Cause: {info['cause']}\n"
                f"Step-by-Step Fix:\n{info['fix']}"
            )
    if matched:
        return "\n\n".join(matched)
    return (
        "=== GENERAL BSOD RECOVERY STEPS ===\n"
        "Suspected Component(s): Windows OS / Drivers / Thermal / RAM\n"
        "1. Run 'DISM /Online /Cleanup-Image /RestoreHealth' and 'sfc /scannow' in Admin Terminal.\n"
        "2. Apply 'Cool Gaming (99% Cap)' on CPU Tuning if crash occurred under gaming load.\n"
        "3. Apply 'PCIe, TDR & MPO Tweaks' on SLI & Multi-GPU to prevent GPU driver timeout resets."
    )

def scan_bsod_dumps() -> str:
    if os.name != "nt":
        return "BSOD minidump scanning is only available on Windows."

    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    sections = ["=== WINDOWS BSOD & MINIDUMP FORENSIC REPORT ==="]

    dump_lines = list()
    minidump_dir = Path(r"C:\Windows\Minidump")
    try:
        if minidump_dir.exists():
            dmps = sorted(minidump_dir.glob("*.dmp"), key=lambda p: p.stat().st_mtime, reverse=True)
            for d in dmps[:10]:
                ts = datetime.datetime.fromtimestamp(d.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                kb = round(d.stat().st_size / 1024, 1)
                dump_lines.append(f"• {d.name}  |  Date: {ts}  |  Size: {kb} KB  |  Path: {d}")
    except PermissionError:
        dump_lines.append("• Access denied reading C:\\Windows\\Minidump (Run Lightning Game as Administrator to inspect dump files).")

    mem_dmp = Path(r"C:\Windows\MEMORY.DMP")
    try:
        if mem_dmp.exists():
            ts = datetime.datetime.fromtimestamp(mem_dmp.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            mb = round(mem_dmp.stat().st_size / (1024 * 1024), 1)
            dump_lines.append(f"• MEMORY.DMP (Full Kernel Dump)  |  Date: {ts}  |  Size: {mb} MB")
    except Exception:
        pass

    sections.append("[1. DETECTED CRASH DUMP FILES (.DMP)]\n" + ("\n".join(dump_lines) if dump_lines else "• No .dmp files found in C:\\Windows\\Minidump (clean or dumps disabled)."))

    ps_cmd = (
        "$ev = Get-WinEvent -FilterHashtable @{LogName='System'; Id=1001,41; StartTime=(Get-Date).AddDays(-30)} -MaxEvents 15 -ErrorAction SilentlyContinue; "
        "if ($ev) { $ev | ForEach-Object { \"[$($_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss'))] ID $($_.Id) ($($_.ProviderName)): $($_.Message -replace '\\r?\\n', ' ')\" } } "
        "else { 'No BSOD BugCheck (1001) or Kernel-Power (41) crashes recorded in the last 30 days.' }"
    )
    event_out = ""
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True, text=True, timeout=4.0, creationflags=flags
        )
        event_out = res.stdout.strip() or "No BSOD events returned."
    except Exception as exc:
        event_out = f"Event log query error: {exc}"

    sections.append("[2. WINDOWS BUGCHECK (1001) & KERNEL-POWER (41) LOGS (LAST 30 DAYS)]\n" + event_out)
    sections.append("[3. COMPONENT & DRIVER CULPRIT ANALYSIS]\n" + _identify_culprit_components(event_out))
    sections.append("[4. AUTOMATED ROOT-CAUSE & FIX RECOMMENDATIONS]\n" + _match_bsod_fix(event_out))
    return "\n\n".join(sections)

def scan_recent_crashes(hours: int = 48) -> str:
    if os.name != "nt":
        return "Windows Event Log scanning is only supported on Windows."
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    ps_cmd = (
        f"$since = (Get-Date).AddHours(-{int(hours)}); "
        "$evs = Get-WinEvent -FilterHashtable @{LogName='Application','System'; Level=1,2,3; StartTime=$since} -MaxEvents 40 -ErrorAction SilentlyContinue | "
        "Where-Object { $_.Id -in 1000,1001,1002,4101,41,6008 }; "
        "if ($evs) { $evs | ForEach-Object { \"[$($_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss'))] [$($_.LogName) ID $($_.Id)] $($_.Message -replace '\\r?\\n', ' ')\" } } "
        f"else {{ 'No critical game crashes, GPU TDR resets (4101), or BSODs found in the last {hours} hours.' }}"
    )
    try:
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=4.0, creationflags=flags)
        out = res.stdout.strip() or f"No critical crash events in the last {hours} hours."
        return f"=== 48-HOUR CRASH & DRIVER STABILITY SCAN ===\n\n{out}\n\n{_identify_culprit_components(out)}\n\n{_match_bsod_fix(out)}"
    except Exception as exc:
        return f"Crash scan failed: {exc}"

def export_crash_report(report_text: str) -> str:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path.home() / "Desktop" / f"LightningGame_BSOD_CrashReport_{ts}.txt"
    out.write_text(report_text, encoding="utf-8")
    return f"Full BSOD & Crash Diagnostic Report exported to:\n{out}"
