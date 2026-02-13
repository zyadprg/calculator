# Modern Scientific Calculator (.exe-ready)

Desktop scientific calculator app built with Python + Tkinter and designed with a modern dark UI.

## Features

- Standard calculator operations: `+`, `-`, `×`, `÷`, `%`
- Scientific functions: `sin`, `cos`, `tan`, `ln`, `log`, `√`, `x²`, `xʸ`, `1/x`, `exp`, `|x|`, sign toggle (`±`)
- Constants: `π`, `e`
- Keyboard support for digits/operators and common controls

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
pyinstaller --noconfirm --onefile --windowed --name ModernScientificCalculator calculator_app.py
```

Your executable will be created at:

- `dist/ModernScientificCalculator.exe`
