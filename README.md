# 🔍 DesktopLens

> **Google Lens for your entire desktop** — capture any area of your screen and instantly search it with Google Lens.

![Python](https://img.shields.io/badge/Python-3.7%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?logo=windows)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

- 🖥️ **Full-screen overlay** — draw a selection box over any part of your screen
- 🔎 **Google Lens search** — instantly opens results in your browser
- ⌨️ **Global hotkey** — trigger from anywhere with `Ctrl + Shift + L`
- ❌ **Quick cancel** — press `Esc` or right-click to dismiss
- 🖼️ **Multi-monitor support** — works across your entire virtual desktop

---

## 🚀 Getting Started

### Prerequisites

- Python 3.7+
- Windows OS

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/albertjaison18/desktop-lens.git
   cd desktop-lens/desktop_lens
   ```

2. **Create a virtual environment** *(recommended)*
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

## ▶️ Usage

Run the app:

```bash
python desktop_lens.py
```

The app runs silently in the background.

| Action | Result |
|---|---|
| `Ctrl + Shift + L` | Open the screen capture overlay |
| Click & Drag | Select the area to search |
| `Esc` / Right-click | Cancel and close the overlay |

Once you release the mouse, the selected region is uploaded and Google Lens opens in your browser automatically.

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `PyQt5` | GUI overlay and screen capture |
| `requests` | Uploading the screenshot to a temporary host |
| `pynput` | Listening for the global hotkey |

Install all with:
```bash
pip install -r requirements.txt
```

---

## ⚙️ How It Works

1. A global keyboard listener waits for `Ctrl + Shift + L`
2. A full-screen transparent overlay is shown with a dark tint
3. You draw a selection rectangle over the area you want to search
4. The cropped image is uploaded to [catbox.moe](https://catbox.moe) (temporary, anonymous hosting)
5. A Google Lens URL is constructed with the image URL and opened in your browser

---

## 📁 Project Structure

```
desktop_lens/
├── desktop_lens.py     # Main application
├── requirements.txt    # Python dependencies
└── desktop_lens.spec   # PyInstaller build spec (for .exe builds)
```

---

## 🏗️ Building a Standalone Executable

You can package this as a `.exe` using PyInstaller:

```bash
pip install pyinstaller
pyinstaller desktop_lens.spec
```

The executable will be in the `dist/` folder.

---

## 📝 License

This project is open source and available under the [MIT License](LICENSE).
