# PC Screen-to-NVR Streaming & Recording Agent

[![Interactive Online Demo](https://img.shields.io/badge/Interactive%20Demo-Try%20Online-10B981?style=for-the-badge)](https://ammaral-saadi.github.io/Portfolio/demos/screen-to-nvr)
[![Portfolio Case Study](https://img.shields.io/badge/Architecture-Case%20Study-0F172A?style=for-the-badge)](https://ammaral-saadi.github.io/Portfolio/projects/pc-screen-to-nvr-streaming-agent)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-NVENC%20%2F%20QSV-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org)
[![RTSP](https://img.shields.io/badge/Protocol-RTSP%20%2F%20ONVIF-0EA5E9?style=for-the-badge)](#)

> **Live Interactive Online Demo:** [https://ammaral-saadi.github.io/Portfolio/demos/screen-to-nvr](https://ammaral-saadi.github.io/Portfolio/demos/screen-to-nvr)  
> **Architecture Case Study:** [https://ammaral-saadi.github.io/Portfolio/projects/pc-screen-to-nvr-streaming-agent](https://ammaral-saadi.github.io/Portfolio/projects/pc-screen-to-nvr-streaming-agent)

Turn any Windows PC or POS workstation into a standards-compliant **H.264 RTSP/ONVIF IP Camera** for 24/7 centralized recording on **Hikvision, Dahua, or any standard NVR**. Captures the screen with near-zero CPU impact via Windows **DXGI Desktop Duplication** and hardware GPU encoding (`h264_nvenc` / `h264_qsv` / `libx264` fallback), served via **MediaMTX** under a self-healing Python watchdog.

---

## System Architecture

```mermaid
flowchart LR
    A[Windows Display<br/>DXGI Desktop Duplication] --> B[FFmpeg Hardware Pipe<br/>NVENC -> QSV -> libx264]
    B --> C[MediaMTX RTSP Server<br/>0.0.0.0:8554 + Watchdog]
    C --> D[Hikvision / Dahua NVR<br/>24/7 Screen Recording]
    C --> E[Flask + Waitress UI<br/>http://localhost:8080]
```

## Key Features

- **Zero-Impact Hardware Capture & Encoding:** Uses Windows DirectX Desktop Duplication API + GPU hardware encoder fallback chain (`h264_nvenc` → `h264_qsv` → `libx264`).
- **Auto-Recovering Python Watchdog (`ServiceWatchdog`):** Automatically restarts FFmpeg or MediaMTX on process crash, signal interruption, or display resolution changes.
- **NVR-Proven Compatibility:** Explicitly binds IPv4 `0.0.0.0` (avoiding Windows IPv6 dual-stack UDP crashes) and maps ONVIF-friendly RTSP paths validated on **Hikvision**, **Dahua**, and **VLC**.
- **Built-In Local Health Dashboard (`:8080`):** Waitress/Flask server reporting live pipeline status and exact copy-ready RTSP URLs.
- **Zero-Terminal Background Autostart:** Includes `install.bat`, `install_startup.bat`, `run_silent.vbs`, and credential rotation utilities (`change_credentials.bat`).

## Quick Start (Windows)

```bash
git clone https://github.com/AmmarAl-saadi/PC-Screen-to-NVR-Agent.git
cd PC-Screen-to-NVR-Agent
copy config.example.yaml config.yaml
```

1. Double-click **`install.bat`** — creates the Python virtual environment, installs dependencies (`requirements.txt`), and downloads `ffmpeg.exe` and `mediamtx.exe` automatically.
2. Double-click **`run.bat`** (or `install_startup.bat` for silent boot autostart).
3. Open **`http://localhost:8080`** to verify pipeline status and copy your NVR stream URL:
   ```text
   rtsp://<username>:<password>@<PC_IP_ADDRESS>:8554/onvif/device_service
   ```

---

## License & Copyright

**Copyright © 2026 Ammar Al-Saadi.** All rights reserved. See [LICENSE](./LICENSE).  
[Portfolio & Live Demos](https://ammaral-saadi.github.io/Portfolio) · [LinkedIn](https://www.linkedin.com/in/ammar-al-saadi) · [GitHub](https://github.com/AmmarAl-saadi) · ammar.bzns@outlook.com
