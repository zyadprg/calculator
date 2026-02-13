import tkinter as tk
from tkinter import ttk


class ModernCalculator(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Modern Calculator")
        self.geometry("360x560")
        self.minsize(320, 500)
        self.configure(bg="#0f1226")

        self.current = "0"
        self.previous = ""
        self.operator = ""
        self.overwrite = False

        self._setup_styles()
        self._build_ui()
        self._bind_keys()
        self._update_display()

    def _setup_styles(self) -> None:
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self.style.configure("Display.TFrame", background="#131735")
        self.style.configure("Root.TFrame", background="#0f1226")

        self.style.configure(
            "History.TLabel",
            background="#131735",
            foreground="#a8afd7",
            font=("Segoe UI", 11),
            anchor="e",
        )
        self.style.configure(
            "Display.TLabel",
            background="#131735",
            foreground="#f7f8ff",
            font=("Segoe UI", 32, "bold"),
            anchor="e",
        )

    def _build_ui(self) -> None:
        root = ttk.Frame(self, style="Root.TFrame", padding=14)
        root.pack(fill="both", expand=True)

        display_box = ttk.Frame(root, style="Display.TFrame", padding=14)
        display_box.pack(fill="x", pady=(0, 12))

        self.history_var = tk.StringVar(value="")
        self.display_var = tk.StringVar(value="0")

        ttk.Label(display_box, textvariable=self.history_var, style="History.TLabel").pack(fill="x")
        ttk.Label(display_box, textvariable=self.display_var, style="Display.TLabel").pack(fill="x", pady=(6, 0))

        keypad = tk.Frame(root, bg="#0f1226")
        keypad.pack(fill="both", expand=True)

        layout = [
            [("AC", "clear", "#2b2f5c"), ("⌫", "delete", "#2b2f5c"), ("%", "percent", "#2b2f5c"), ("÷", "/", "#6c5cff")],
            [("7", "7", "#191d40"), ("8", "8", "#191d40"), ("9", "9", "#191d40"), ("×", "*", "#6c5cff")],
            [("4", "4", "#191d40"), ("5", "5", "#191d40"), ("6", "6", "#191d40"), ("−", "-", "#6c5cff")],
            [("1", "1", "#191d40"), ("2", "2", "#191d40"), ("3", "3", "#191d40"), ("+", "+", "#6c5cff")],
            [("0", "0", "#191d40"), (".", "decimal", "#191d40"), ("=", "equals", "#31d9ff")],
        ]

        for r, row in enumerate(layout):
            keypad.grid_rowconfigure(r, weight=1)
            col = 0
            for text, value, color in row:
                span = 2 if (r == 4 and text == "0") else 1
                button = tk.Button(
                    keypad,
                    text=text,
                    command=lambda val=value: self._press(val),
                    bg=color,
                    activebackground="#8b95ff",
                    fg="#f7f8ff",
                    activeforeground="#ffffff",
                    relief="flat",
                    borderwidth=0,
                    font=("Segoe UI", 18, "bold"),
                    cursor="hand2",
                )
                button.grid(row=r, column=col, columnspan=span, sticky="nsew", padx=5, pady=5, ipady=12)
                for c in range(col, col + span):
                    keypad.grid_columnconfigure(c, weight=1)
                col += span

    def _bind_keys(self) -> None:
        self.bind("<Key>", self._on_key)

    def _on_key(self, event: tk.Event) -> None:
        key = event.keysym
        char = event.char

        if char.isdigit():
            self._press(char)
        elif char in "+-*/":
            self._press(char)
        elif char == ".":
            self._press("decimal")
        elif char == "%":
            self._press("percent")
        elif key in ("Return", "equal"):
            self._press("equals")
        elif key == "BackSpace":
            self._press("delete")
        elif key in ("Escape",) or char.lower() == "c":
            self._press("clear")

    def _format_result(self, value: float) -> str:
        if value == float("inf") or value == float("-inf") or value != value:
            return "Error"
        rounded = round(value, 9)
        return f"{rounded:g}"

    def _calculate(self, a: str, b: str, op: str) -> float:
        x = float(a)
        y = float(b)
        if op == "+":
            return x + y
        if op == "-":
            return x - y
        if op == "*":
            return x * y
        if op == "/":
            return float("nan") if y == 0 else x / y
        return y

    def _press(self, value: str) -> None:
        if value.isdigit():
            self._input_digit(value)
        elif value == "decimal":
            self._input_decimal()
        elif value == "clear":
            self._clear_all()
        elif value == "delete":
            self._backspace()
        elif value == "percent":
            self.current = self._format_result(float(self.current) / 100)
        elif value in "+-*/":
            self._choose_operator(value)
        elif value == "equals":
            self._run_equals()

        self._update_display()

    def _input_digit(self, digit: str) -> None:
        if self.overwrite or self.current == "Error":
            self.current = digit
            self.overwrite = False
            return
        self.current = digit if self.current == "0" else self.current + digit

    def _input_decimal(self) -> None:
        if self.overwrite or self.current == "Error":
            self.current = "0."
            self.overwrite = False
            return
        if "." not in self.current:
            self.current += "."

    def _clear_all(self) -> None:
        self.current = "0"
        self.previous = ""
        self.operator = ""
        self.overwrite = False

    def _backspace(self) -> None:
        if self.overwrite or self.current == "Error":
            return
        self.current = self.current[:-1] if len(self.current) > 1 else "0"

    def _choose_operator(self, next_operator: str) -> None:
        if self.operator and not self.overwrite:
            self.current = self._format_result(self._calculate(self.previous, self.current, self.operator))
        self.previous = self.current
        self.operator = next_operator
        self.overwrite = True

    def _run_equals(self) -> None:
        if not self.operator or not self.previous:
            return
        self.current = self._format_result(self._calculate(self.previous, self.current, self.operator))
        self.previous = ""
        self.operator = ""
        self.overwrite = True

    def _update_display(self) -> None:
        self.display_var.set(self.current)
        self.history_var.set(f"{self.previous} {self.operator}" if self.previous and self.operator else "")


if __name__ == "__main__":
    app = ModernCalculator()
    app.mainloop()
