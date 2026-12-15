"""Entry point for Lightning Game (Single-Instance Enforced)."""

import ctypes
import os
import sys
import traceback
from pathlib import Path
from gameboost.ui import run

if __name__ == "__main__":
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("BOBJoke22.LightningGame.App.1")
            mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "Global\\BOBJoke22_LightningGame_SingleInstance")
            if ctypes.windll.kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
                hwnd = ctypes.windll.user32.FindWindowW(None, "Lightning Game")
                if hwnd:
                    ctypes.windll.user32.ShowWindow(hwnd, 9)
                    ctypes.windll.user32.SetForegroundWindow(hwnd)
                sys.exit(0)
        except Exception:
            pass
    try:
        start_minimized = "--minimized" in sys.argv
        run(start_minimized=start_minimized)
    except Exception:
        log_dir = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "FrameRateFoundry"
        log_dir.mkdir(parents=True, exist_ok=True)
        (log_dir / "runtime.log").write_text(traceback.format_exc(), encoding="utf-8")
