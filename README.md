# 🔒 AI Privacy Guard
### Real-Time Facial Recognition Security System

> Watches your webcam, knows who's there, and reacts — automatically locking your workstation when a stranger is detected, or minimizing everything when someone walks up behind you.

---


## 📌 Overview

**AI Privacy Guard** is a real-time webcam security system that uses facial recognition to monitor who is in front of your screen and takes automatic system-level actions based on what it sees.

No cloud. No server. Runs entirely on your local machine.

**How it reacts:**

| Scenario | Action |
|----------|--------|
| Owner only | ✅ Do nothing — you're safe |
| Owner + Stranger | 🗕 Minimize all windows |
| Stranger only | 🔒 Lock workstation + 📸 Save photo to logs |

---

## ✨ Features

- 🎯 **Face Detection** — MTCNN detects and crops all faces in each webcam frame
- 🧠 **Face Recognition** — InceptionResnetV1 converts each face to a 512-dimensional embedding and computes Euclidean distance against the owner
- ⚡ **GPU-Aware** — auto-detects CUDA and runs on GPU if available, falls back to CPU seamlessly
- 🔒 **Workstation Lock** — calls Windows `LockWorkStation()` API via `ctypes` on intruder detection
- 🗕 **Window Minimizer** — simulates `Win+M` via `pyautogui` when owner and stranger are both present
- 📸 **Intruder Logging** — saves timestamped JPGs (`stranger_YYYYMMDD_HHMMSS.jpg`) to a `logs/` folder every time a stranger is detected
- ⏱️ **Cooldown System** — 3-second `ACTION_COOLDOWN` prevents repeated triggers on the same event
- 🖥️ **Live UI Overlay** — displays `SAFE` / `MIXED` / `INTRUDER` status + real-time FPS counter on the webcam feed
- 🔁 **Auto-Resume** — `SYSTEM_LOCKED` flag pauses monitoring after a lock and polls until the screen is unlocked before resuming

---

## 🧠 How the Recognition Works

```
Startup
  └── Encode owner.jpeg → 512-dim embedding vector

Every Frame
  └── Capture frame via OpenCV
      └── MTCNN detects all faces → bounding boxes
          └── InceptionResnetV1 encodes each face → embedding
              └── Euclidean distance vs owner embedding
                  ├── distance < 0.7  →  Owner
                  └── distance ≥ 0.7  →  Stranger
```

The 0.7 threshold is based on the VGGFace2 pretrained model's distance space — faces within 0.7 are considered the same person.

---

## 🛠 Tech Stack

| Category | Technology |
|----------|------------|
| Deep Learning | PyTorch |
| Face Detection | MTCNN (facenet-pytorch) |
| Face Recognition | InceptionResnetV1 (facenet-pytorch, pretrained on VGGFace2) |
| Camera & Display | OpenCV (cv2) |
| Image Processing | Pillow (PIL) |
| Workstation Lock | ctypes (Windows API) |
| Window Control | pyautogui |
| GPU Support | CUDA (auto-detected) |

> ⚠️ **Windows Only** — the workstation lock feature uses `ctypes` to call `LockWorkStation()`, which is a Windows-only API. The face recognition and detection will work on any OS, but the lock action will not.

---

## 📁 Project Structure

```
ai-privacy-guard/
├── main.py                  # Entry point — runs the webcam loop
├── owner.jpeg               # Your photo (you add this — not committed)
├── requirements.txt         # All dependencies
├── logs/                    # Auto-created — timestamped intruder photos saved here
│   └── stranger_20250610_142301.jpg
└── README.md
```

> **Note:** Model weights for MTCNN and InceptionResnetV1 are downloaded automatically by `facenet-pytorch` on first run (~100MB). They are cached locally and not committed to the repo.

---

## 🚀 Setup & Usage

### Prerequisites
- Python 3.8+
- Windows OS
- Webcam
- NVIDIA GPU with CUDA for faster inference *(Optional)* 

### 1. Clone the repo
```bash
git clone https://github.com/Ayush2496/ai-privacy-guard.git
cd ai-privacy-guard
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

`requirements.txt`:
```
torch
torchvision
facenet-pytorch
opencv-python
pyautogui
Pillow
```

> For GPU support, install the CUDA version of PyTorch from [pytorch.org](https://pytorch.org/get-started/locally/) instead of the default pip version.

### 3. Add your photo
Place a clear, front-facing photo of yourself named `owner.jpeg` in the project root:
```
ai-privacy-guard/
└── owner.jpeg   ← add this
```
Tips for best accuracy:
- Well-lit, front-facing photo
- Similar lighting to your typical workspace
- No sunglasses or heavy obstructions

### 4. Run
```bash
python main.py
```

On first run, `facenet-pytorch` will automatically download the model weights (~100MB). This only happens once — they're cached after that.

---

## ⚙️ Configuration

You can tweak these constants at the top of `main.py`:

| Constant | Default | Description |
|----------|---------|-------------|
| `DISTANCE_THRESHOLD` | `0.7` | Euclidean distance below which a face is considered the owner. Lower = stricter. |
| `ACTION_COOLDOWN` | `3` | Seconds between repeated action triggers |

---

## 📂 Logs

Every time a stranger is detected, a photo is saved to the `logs/` folder:
```
logs/
├── stranger_20250610_142301.jpg
├── stranger_20250610_142305.jpg
└── ...
```
The `logs/` folder is auto-created on first run if it doesn't exist.

---

## LICENSE

MIT — see [LICENSE](./LICENSE) for details.
