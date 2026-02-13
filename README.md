# Modern Calculator (.exe-ready)

Desktop calculator app built with Python + Tkinter and designed with a modern dark UI.

## Run locally

```bash
python3 calculator_app.py
```

## Build Windows `.exe`

Install PyInstaller:

```bash
pip install pyinstaller
```

Build executable:

```bash
pyinstaller --noconfirm --onefile --windowed --name ModernCalculator calculator_app.py
```

Your executable will be created at:

- `dist/ModernCalculator.exe`
