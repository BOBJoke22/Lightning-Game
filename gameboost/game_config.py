"""Universal backup-first game config scanner and optimizer for all PC games."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import os
import re
import shutil

SECTION = "[SystemSettings]"

PRESETS = {
    "Legacy GPU Max FPS (GTX 10/16 & RTX 20)": {
        "r.ShadowQuality": "1",
        "r.VolumetricFog": "0",
        "r.RayTracing": "0",
        "r.SSR.Quality": "0",
        "r.BloomQuality": "0",
        "r.LensFlareQuality": "0",
        "r.Streaming.MipBias": "0",
        "r.MaxAnisotropy": "8",
        "r.Tonemapper.Sharpen": "1.0",
        "r.ScreenPercentage": "60",
        "r.PostProcessAAQuality": "1",
    },
    "4K Crisp & High-FPS": {
        "r.ShadowQuality": "1",
        "r.VolumetricFog": "0",
        "r.Streaming.MipBias": "0",
        "r.MaxAnisotropy": "16",
        "r.Tonemapper.Sharpen": "1.2",
        "r.ScreenPercentage": "65",
        "r.PostProcessAAQuality": "2",
    },
    "Balanced (1080p / 1440p)": {
        "r.ShadowQuality": "2",
        "r.VolumetricFog": "0",
        "r.Streaming.MipBias": "0",
        "r.MaxAnisotropy": "8",
    },
}

SETTINGS = PRESETS["Balanced (1080p / 1440p)"]

def _user_game_roots() -> list[Path]:
    home = Path.home()
    candidates = [
        home / "Documents",
        home / "OneDrive" / "Documents",
        home / "Saved Games",
    ]
    return [p for p in candidates if p.is_dir()]

def scan_all_games() -> list[Path]:
    """Fast scan of Documents, OneDrive/Documents, and Saved Games (max depth 4)."""
    target_names = {
        "engine.ini", "gameusersettings.ini", "consolevariables.ini",
        "profileoptions_profile", "user.cfg", "settings.ini", "graphics.ini"
    }
    found: set[Path] = set()
    for root in _user_game_roots():
        for dirpath, dirnames, filenames in os.walk(root):
            rel_depth = len(Path(dirpath).relative_to(root).parts)
            if rel_depth >= 4:
                dirnames[:] = []
                continue
            for fname in filenames:
                low = fname.lower()
                if ".backup-" in low:
                    continue
                if low in target_names or ("gamerprofile" in low and low.endswith(".xml")):
                    found.add(Path(dirpath) / fname)
    return sorted(found)

def find_config_files(game_folder: str) -> list[Path]:
    root = Path(game_folder).expanduser()
    if not root.is_dir():
        raise ValueError("Choose an existing game installation folder.")
    target_names = {
        "engine.ini", "gameusersettings.ini", "consolevariables.ini",
        "profileoptions_profile", "user.cfg", "settings.ini", "graphics.ini"
    }
    found: set[Path] = set()
    for dirpath, dirnames, filenames in os.walk(root):
        for fname in filenames:
            low = fname.lower()
            if ".backup-" in low:
                continue
            if low in target_names or ("gamerprofile" in low and low.endswith(".xml")):
                found.add(Path(dirpath) / fname)
    return sorted(found)

def apply_balanced_settings(original: str, preset_name: str = "Balanced (1080p / 1440p)") -> str:
    active_settings = PRESETS.get(preset_name, SETTINGS)
    lines = original.splitlines()
    section_start = next(
        (i for i, line in enumerate(lines) if line.strip().lower() == SECTION.lower()),
        None,
    )
    if section_start is None:
        if lines and lines[-1].strip():
            lines.append("")
        lines.extend([SECTION, *[f"{key}={value}" for key, value in active_settings.items()]])
        return "\n".join(lines) + ("\n" if original.endswith(("\n", "\r")) or not original else "")

    section_end = next(
        (i for i in range(section_start + 1, len(lines)) if re.match(r"\s*\[.+\]", lines[i])),
        len(lines),
    )
    found: set[str] = set()
    for index in range(section_start + 1, section_end):
        match = re.match(r"\s*([^=;\s]+)\s*=", lines[index])
        if match and match.group(1) in active_settings:
            key = match.group(1)
            lines[index] = f"{key}={active_settings[key]}"
            found.add(key)
    insert_at = section_end
    additions = [f"{key}={value}" for key, value in active_settings.items() if key not in found]
    lines[insert_at:insert_at] = additions
    return "\n".join(lines) + ("\n" if original.endswith(("\n", "\r")) else "")

def _optimize_generic_text(text: str, preset_name: str) -> str:
    is_aggressive = "4K" in preset_name or "Legacy" in preset_name
    scale = "0.550000" if is_aggressive else "0.750000"
    density = "0.60" if is_aggressive else "0.80"

    space_rules = {
        "GstRender.ResolutionScale": scale,
        "GstRender.ShadowQuality": "0" if "Legacy" in preset_name else "1",
        "GstRender.LightingQuality": "0" if "Legacy" in preset_name else "1",
        "GstRender.AmbientOcclusion": "0",
        "GstRender.ReflectionQuality": "0" if "Legacy" in preset_name else "1",
        "r_supersample": "0",
        "ph_advanced_physX": "0",
    }
    for key, val in space_rules.items():
        text = re.sub(rf"^({re.escape(key)}\s+).*$", rf"\g<1>{val}", text, flags=re.MULTILINE)

    text = re.sub(r'PixelDensity="[^"]*"', f'PixelDensity="{density}"', text)
    text = re.sub(r'SanFranciscoFog="[^"]*"', 'SanFranciscoFog="0"', text)
    text = re.sub(r'ExtraDetails="[^"]*"', 'ExtraDetails="0"', text)
    if "Legacy" in preset_name:
        text = re.sub(r'ShadowQuality="[^"]*"', 'ShadowQuality="1"', text)

    kv_rules = {
        "ResolutionQuality": "60.000000" if "Legacy" in preset_name else ("65.000000" if "4K" in preset_name else "80.000000"),
        "sg.ShadowQuality": "0" if "Legacy" in preset_name else "1",
        "sg.EffectsQuality": "0" if "Legacy" in preset_name else "1",
        "sg.FoliageQuality": "1",
        "sg.PostProcessQuality": "1",
    }
    for key, val in kv_rules.items():
        text = re.sub(rf"^({re.escape(key)}\s*=\s*).*$", rf"\g<1>{val}", text, flags=re.MULTILINE)

    return text

def boost_config(path: Path, preset_name: str = "Balanced (1080p / 1440p)") -> Path:
    if not path.is_file():
        raise ValueError("Choose an existing configuration file.")
    original = path.read_text(encoding="utf-8-sig", errors="replace")

    if path.name.lower() in {"engine.ini", "consolevariables.ini"}:
        updated = apply_balanced_settings(original, preset_name=preset_name)
    else:
        updated = _optimize_generic_text(original, preset_name)

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = path.with_name(f"{path.name}.backup-{stamp}")
    shutil.copy2(path, backup)
    path.write_text(updated, encoding="utf-8")
    return backup
