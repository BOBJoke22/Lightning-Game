"""Manage Windows Startup shortcut so Lightning Game appears with its icon in Task Manager."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

def _startup_shortcut_path() -> Path:
    appdata = os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))
    return Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / "Lightning Game.lnk"

def _startup_command() -> tuple[str, str, str, str]:
    pyw = Path(sys.executable).with_name("pythonw.exe")
    if not pyw.exists():
        pyw = Path(sys.executable)
    root = Path(__file__).resolve().parent.parent
    main_script = root / "main.py"
    ico = root / "assets" / "lightning_game.ico"
    return str(pyw), f'"{main_script}" --minimized', str(root), str(ico)

def is_startup_enabled() -> bool:
    return os.name == "nt" and _startup_shortcut_path().exists()

def set_startup_enabled(enable: bool) -> bool:
    if os.name != "nt":
        return False
    lnk = _startup_shortcut_path()
    old_lnk = lnk.with_name("FrameRate Foundry.lnk")
    if old_lnk.exists():
        old_lnk.unlink(missing_ok=True)
    pyw, args, workdir, ico = _startup_command()
    if enable:
        lnk.parent.mkdir(parents=True, exist_ok=True)
        ps = (
            f'$ws = New-Object -ComObject WScript.Shell; '
            f'$s = $ws.CreateShortcut("{lnk}"); '
            f'$s.TargetPath = "{pyw}"; '
            f'$s.Arguments = \'{args}\'; '
            f'$s.WorkingDirectory = "{workdir}"; '
            f'$s.IconLocation = "{ico}"; '
            f'$s.Save()'
        )
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], creationflags=flags)
    else:
        lnk.unlink(missing_ok=True)
    return is_startup_enabled()
