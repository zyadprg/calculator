# Intelligent Modern Scientific Calculator (.exe-ready)

A desktop scientific calculator built with Python + Tkinter, now with a smarter expression engine and a more polished interface.

## What's new

- Intelligent expression evaluation with parentheses and mixed operations (`(2+3)*sin(30)` style)
- Scientific functions: `sin`, `cos`, `tan`, `ln`, `log`, `sqrt`, `exp`, `abs`
- Constants and helpers: `pi`, `e`, `Ans`, power (`^`), modulo (`%`), sign toggle (`±`)
- Degree/Radian mode toggle for trigonometric functions
- Calculation history panel (click an entry to reuse the expression)
- Light/Dark theme toggle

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
pyinstaller --noconfirm --onefile --windowed --name IntelligentScientificCalculator calculator_app.py
```

Output executable:

- `dist/IntelligentScientificCalculator.exe`
