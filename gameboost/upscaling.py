"""Multi-vendor upscaling methods (NVIDIA, AMD FSR, Intel XeSS, OptiScaler) and resolution calculator."""

from __future__ import annotations

UPSCALING_METHODS = {
    "AMD FSR (FidelityFX Super Resolution)": (
        "BEST FOR: GTX 10/16-series, RTX 20/30-series, AMD Radeon, and Intel GPUs.\n\n"
        "How to Enable:\n"
        "1. Open your game's Graphics / Display settings and look for 'AMD FSR 2' or 'FSR 3'.\n"
        "2. Keep Display Resolution at your screen's native resolution (e.g., 3840x2160 for 4K).\n"
        "3. Set FSR Mode to 'Performance' (for 4K screens on GTX 10-series) or 'Balanced' / 'Quality' (for 1080p/1440p).\n"
        "4. Set FSR Sharpness to 50%-70% so distant edges stay crisp without shimmer."
    ),
    "Intel XeSS (Xe Super Sampling)": (
        "BEST FOR: Intel Arc / Core Ultra laptops (DP4a/XMX) AND works on NVIDIA GTX/RTX & AMD GPUs.\n\n"
        "How to Enable:\n"
        "1. In supported modern titles, select 'Intel XeSS' under Anti-Aliasing / Upscaling.\n"
        "2. XeSS often provides cleaner edge stability and less fizzle than FSR 2 on older NVIDIA GTX cards.\n"
        "3. Use 'Performance' or 'Balanced' when outputting to a 4K 60Hz display.\n"
        "4. Pair with in-game sharpening or NVIDIA Image Scaling sharpening at ~40%."
    ),
    "NVIDIA Image Scaling (NIS) / DLSS": (
        "BEST FOR: Games with NO built-in upscaler (like Watch Dogs 2 or NFS Heat) on GTX/RTX cards.\n\n"
        "How to Enable:\n"
        "1. For RTX 20/30-series: Enable 'NVIDIA DLSS' directly inside the game menu (Quality or Balanced).\n"
        "2. For GTX 10/16-series (or older games without DLSS/FSR): Open NVIDIA Control Panel -> Manage 3D settings -> "
        "turn 'Image Scaling' ON (set Sharpening to 45%-55%).\n"
        "3. In-game, drop your resolution to 1920x1080 (on a 4K screen) or 1600x900 (on a 1080p screen)—NVIDIA's driver "
        "will automatically upscale and sharpen it to fill your display."
    ),
    "OptiScaler (Universal DLSS -> FSR / XeSS Bridge)": (
        "BEST FOR: Single-player games that ONLY offer NVIDIA DLSS, allowing GTX/AMD/Intel GPUs to use FSR 3 or XeSS instead.\n\n"
        "How to Use Safely:\n"
        "1. Download OptiScaler ONLY from its official GitHub page (button below).\n"
        "2. Copy the files into the game's main executable folder next to the game .exe following its install guide.\n"
        "3. Press 'Insert' in-game to switch the upscaler backend between AMD FSR and Intel XeSS.\n"
        "4. WARNING: Never use DLL-replacement tools in multiplayer or anti-cheat-protected games."
    ),
}

DISPLAY_TARGETS = {
    "4K UHD (3840x2160)": (3840, 2160),
    "1440p QHD (2560x1440)": (2560, 1440),
    "1080p FHD (1920x1080)": (1920, 1080),
}

QUALITY_SCALES = {
    "Ultra Quality (77% scale - Max Clarity)": 0.77,
    "Quality (67% scale - Crisp & Smooth)": 0.67,
    "Balanced (59% scale - Great 4K Sweet Spot)": 0.59,
    "Performance (50% scale - Max FPS Boost)": 0.50,
}

def calculate_render_res(target_label: str, quality_label: str) -> str:
    w, h = DISPLAY_TARGETS.get(target_label, (3840, 2160))
    scale = QUALITY_SCALES.get(quality_label, 0.50)
    rw = int(round((w * scale) / 2.0) * 2)
    rh = int(round((h * scale) / 2.0) * 2)
    pct = int(round(scale * 100))
    return f"Render: {rw}x{rh} ({pct}%) -> {w}x{h}"

GUIDANCE = UPSCALING_METHODS["AMD FSR (FidelityFX Super Resolution)"]


