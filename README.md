# ⚡ Lightning Game (v1.0)

**An ultra-lightweight (`0%` idle CPU), open-source Windows 10 & Windows 11 gaming performance, thermal management, SLI/multi-GPU, BSOD forensics, and system stability suite.**

> **🚧 v1.0 Early Release Notice:**  
> Lightning Game v1.0 is our first public open-source release and is actively under development. Because Windows laptops and desktops use different OEM firmware, some low-level hardware features (such as GPU wattage limits or Modern Standby power controls) may behave differently or be restricted by your motherboard/laptop BIOS. Continuous improvements and new hardware profiles are actively being added!

---

## 🎯 Why Lightning Game Exists

Most gaming "boosters" run heavy background overlays, eat 5%–15% CPU while idling, or apply irreversible registry hacks without backups. **Lightning Game** was engineered from the ground up with four strict rules:

1. **Zero Background Drag (`0%` Idle CPU):** Built on an event-driven architecture with zero background polling loops when minimized to the Windows System Tray. Every single CPU cycle goes to your game.
2. **Reversible & `.backup` Protected:** Never modifies a single game config file without first saving a timestamped `.backup` copy right next to the original—with 1-click restoration anytime.
3. **Thermal-First Gaming Performance:** On gaming and thin-and-light laptops, the CPU and GPU share the same copper heat pipes. Running both at 100% causes CPU heat to saturate the heatsink and throttle your GPU. Lightning Game lets you split AC/DC power limits and cap Turbo heat spikes so your GPU holds peak boost clocks without thermal stuttering.
4. **Full Hardware & Diagnostic Transparency:** Built-in tools for legacy and modern **SLI / NVLink / CrossFire** setups, **30 Windows BSOD Stop Codes** with suspected component attribution, and on-demand **Heuristic Threat & Crypto-Miner Scanning**.

---

## 🛠️ Complete Feature Breakdown (All 8 Modules)

### 1. 🔋 Independent CPU & GPU Power Profiles (Plugged In vs. Battery)
- **Split AC / DC Power Control:** Configure separate CPU and GPU power limits when **Plugged In (AC)** vs. **On Battery (DC)**. For example, lock **AC GPU to `100% Extreme Overdrive`** while setting **AC CPU to `70% Medium Power`** to drop laptop temperatures by 10°C–15°C without losing GPU frame rates.
- **One-Click Presets:** Instantly switch between **Max FPS (`100% GPU + 100% CPU`)**, **Cool Gaming (`100% GPU + 70% CPU`)**, and **Silent / Battery Saver (`30%`)**.
- **Permanent Power Scheme Lock:** Writes your chosen limits directly into Windows' active power scheme (`powercfg`) so they survive reboots, alongside **Standby RAM Flushing**, **Background Service Pausing**, and **1-Click Restore All Defaults**.

### 2. 🧠 4-Tier CPU Tuning & Live Process Priority Booster (190+ Models)
- **Cascading 4-Tier Hardware Selector:** Pick **1. Brand** (`Intel`, `AMD`, `Qualcomm`) -> **2. Generation** -> **3. System Type** (`Desktop PC`, `Gaming Laptop`, `Standard Thin-and-Light Laptop`) -> **4. Exact CPU Model**.
- **Thermal Caps & Core Unparking:** Apply **`99%` Cool Gaming Cap** (disables aggressive 98°C Turbo voltage spikes while keeping all physical cores unparked and awake), **`95%` Ultra-Cool Cap**, or **`100%` Full Uncapped**.
- **Live Game Priority Booster:** Scan active processes in real time and elevate your game's `.exe` to **High CPU Priority** so Windows schedules game threads ahead of background tasks.

### 3. 🎮 4-Tier GPU Tier & Display Optimization (145+ Individual Models)
- **Granular VRAM & Variant Profiles:** Covers 145+ individual NVIDIA GeForce (`GTX 900` through `RTX 50-series`), AMD Radeon (`RX 500` through `RX 9000`), and Intel (`Arc` & `Iris/UHD`) cards—differentiating `8GB`, `12GB`, `16GB`, `24GB`, `Ti`, `Super`, `Max-Q`, and `SLI` models.
- **Windows Display & Driver Checks:** Verify **Windows Game Mode** and **Hardware-Accelerated GPU Scheduling (HAGS)** status, view the **NVIDIA 3D Settings Optimization Blueprint**, and jump straight to Windows Graphics Settings.

### 4. 🔗 SLI, NVLink & Multi-GPU Control Center (Desktop & Dual-GPU Laptops)
- **Live Multi-GPU & Registry Topology Scanner:** Automatically detects installed discrete GPUs, VRAM capacities, temperatures, active PCIe link speeds (`Gen3/Gen4 x16` vs. `x8+x8`), and Windows Registry SLI driver flags.
- **4-Part Multi-GPU Configuration:** Customize **1. SLI Rig** (`2-Way`, `3-Way`, `4-Way SLI`, `NVLink`, `Dual-GPU SLI Laptops`, `AMD CrossFire`), **2. Render Mode** (`Force AFR2` for DX11 scaling, `Force AFR1`, `Single-GPU` for DX12 anti-stutter, or `Dedicated GPU #2 PhysX`), **3. Bridge Type** (`HB Bridge`, `NVLink`, `MXM Internal`, `Ribbon`), and **4. Frame Pacing Strategy**.
- **Real Anti-Crash & Anti-Flicker Registry Tweaks:** Disables **PCIe Link State Power Management (ASPM)** so secondary GPUs never downclock mid-frame, extends Windows **GPU TDR Driver Timeout (`TdrDelay = 8s`)**, disables **Windows MPO (`OverlayTestMode = 5`)** to stop SLI black-screen flickering, and applies a **90% Dual-GPU Thermal Cap**.

### 5. 🛠️ Safe Multi-Engine Game Config Booster (`.backup` Protected)
- **Automatic Multi-Drive Discovery:** Scans `Documents`, `%LOCALAPPDATA%`, `Saved Games`, and Steam/Epic folders for Unreal Engine, Unity, Frostbite, and custom `.ini` / `.xml` game configuration files.
- **Smart Optimization Presets:** Apply **4K Crisp & High-FPS**, **Legacy GPU Max FPS**, or **Balanced Settings** to trim unexposed Volumetric Fog, SSAA, and heavy shadow cascades.
- **Guaranteed `.backup` Safety:** Automatically saves a timestamped `.backup` file beside every modified config, with a **1-Click Restore Original `.backup`** button.

### 6. 📐 Multi-Vendor Upscaling Center (AMD FSR / Intel XeSS / NVIDIA)
- **Exact Internal Render Resolution Calculator:** Select your monitor target (`4K UHD`, `1440p QHD`, `1080p FHD`, `Ultrawide`) and Quality/Performance preset (`Ultra Quality`, `Quality`, `Balanced`, `Performance`, `Ultra Performance`) to calculate exact internal render dimensions and estimated GPU workload savings.
- **Universal GPU Support:** Works for modern RTX/RDNA cards as well as older GTX 10-series and integrated graphics via **AMD FSR**, **Intel XeSS**, **NVIDIA Image Scaling**, and **OptiScaler**.

### 7. 🩺 BSOD Minidump & 48-Hour Crash Forensic Analyzer
- **Post-BSOD Forensic Collection:** Scans `C:\Windows\Minidump\*.dmp` and `C:\Windows\MEMORY.DMP` alongside Windows System Event Logs (**BugCheck `Event ID 1001`** and **Kernel-Power `Event ID 41`**).
- **30 Built-In BSOD Stop Codes & Component Culprit Attribution:** Automatically identifies faulting `.sys` drivers (`nvlddmkm.sys`, `amdkmdag.sys`, `dxgkrnl.sys`, `stornvme.sys`, `ntoskrnl.exe`, `vgc.sys`, `EasyAntiCheat`, etc.) and maps **30 Windows Blue Screen Stop Codes** to their exact **Suspected Component(s)**, **Root Cause**, and **Step-by-Step Fix**.
- **1-Click Desktop Diagnostic Export:** Saves a timestamped `.txt` forensic report directly to your Desktop.

### 8. 🛡️ On-Demand AI Heuristic Threat Scanner & Windows Security Helper
- **Zero-Lag Threat & Crypto-Miner Hunter:** Inspects active processes, disguised Windows binaries running outside `System32`, hidden CPU/GPU crypto-miner signatures (`xmrig`, `stratum+tcp`), suspicious `%TEMP%` executables, and obfuscated startup registry entries strictly on demand (`0%` background CPU).
- **Windows Security & Defender Gaming Integration:** Check live Microsoft Defender Real-Time/Tamper Protection status, add trusted game folders to Defender exclusions to prevent mid-game scan stutters, add **`Scan with Lightning AI Security`** to Windows File Explorer's right-click `.exe` menu, or trigger **Quick**, **Deep Full**, and **Offline Boot Rootkit Scans**.

---

## 💻 System Requirements

- **OS:** Windows 10 (64-bit) or Windows 11 (64-bit)
- **Python:** Python 3.10 – 3.12+
- **Privileges:** Standard user supported; **Run as Administrator** recommended for `powercfg` scheme writes, `HKLM` registry tweaks (`TdrDelay` / `MPO`), and reading `C:\Windows\Minidump`.

---

## 🚀 Installation & Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Lightning-Game
   ```

2. **Install required Python packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch Lightning Game:**
   ```bash
   python main.py
   ```
   *(Or use the included syntax-validated launcher script in PowerShell: `powershell -ExecutionPolicy Bypass -File run.ps1`)*

---

## 💬 Feedback, Bug Reports & Feature Polls

Have a bug report, a CPU/GPU/SLI setup you want added, or want to vote on future features (including our **Community Poll on a Built-In Real-Time Anti-Virus with Gaming Mode**)?  

👉 **[Submit Feedback & Vote on the Lightning Game Google Form](https://docs.google.com/forms/d/e/1FAIpQLSeMrxN59mTWqMJh4yBTsfcZWfOlIa5VoIsD__jGJ9vox3kbNA/viewform?usp=dialog)** *(Click **Tour & Feedback** inside the app anytime!)*

---

## 📄 License

This project is open-source and released under the **MIT License** — see the [LICENSE](LICENSE) file for full details.

---

## ⚠️ Windows Smart App Control / SmartScreen Note

Because **Lightning Game** is a free, community-driven open-source project without a paid commercial code-signing certificate, **Windows Smart App Control** or **SmartScreen** may block the standalone `.exe` release. If Smart App Control is enabled on your PC, simply clone the repository and run directly from source using `python main.py` (100% transparent and unrestricted).

