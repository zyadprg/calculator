import ast
import math
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass
class Palette:
    bg: str
    panel: str
    panel_2: str
    text: str
    muted: str
    digit: str
    op: str
    action: str
    equal: str


class SafeEvaluator:
    """Small safe expression evaluator for scientific operations."""

    def __init__(self, degrees_mode: bool = True) -> None:
        self.degrees_mode = degrees_mode

    def evaluate(self, expression: str) -> float:
        normalized = expression.replace("^", "**").replace("×", "*").replace("÷", "/")
        tree = ast.parse(normalized, mode="eval")
        return float(self._eval_node(tree.body))

    def _eval_node(self, node):  # noqa: ANN001
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = self._eval_node(node.operand)
            return +value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.Pow):
                return left**right
            if isinstance(node.op, ast.Mod):
                return left % right
            raise ValueError("Unsupported operator")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            func_name = node.func.id
            args = [self._eval_node(arg) for arg in node.args]
            return self._call_func(func_name, args)
        if isinstance(node, ast.Name):
            constants = {"pi": math.pi, "e": math.e, "ans": 0.0}
            if node.id in constants:
                return constants[node.id]
        raise ValueError("Unsafe expression")

    def _call_func(self, name: str, args: list[float]) -> float:
        if len(args) != 1:
            raise ValueError("Only unary functions supported")
        value = args[0]
        trig_value = math.radians(value) if self.degrees_mode else value

        if name == "sin":
            return math.sin(trig_value)
        if name == "cos":
            return math.cos(trig_value)
        if name == "tan":
            return math.tan(trig_value)
        if name == "sqrt":
            return math.sqrt(value)
        if name == "ln":
            return math.log(value)
        if name == "log":
            return math.log10(value)
        if name == "abs":
            return abs(value)
        if name == "exp":
            return math.exp(value)
        raise ValueError("Function not allowed")


class ModernCalculator(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Intelligent Scientific Calculator")
        self.geometry("460x720")
        self.minsize(420, 680)

        self.light = Palette("#f5f7ff", "#ffffff", "#eef2ff", "#191b2e", "#5e6487", "#e6ebff", "#7f5cff", "#b5bdf8", "#31b8ff")
        self.dark = Palette("#0e1128", "#131735", "#1b2152", "#f7f8ff", "#a8afd7", "#1a2047", "#7f5cff", "#353d79", "#31d9ff")
        self.palette = self.dark

        self.current_expression = ""
        self.last_answer = 0.0
        self.degrees_mode = True
        self.history_entries: list[str] = []

        self._setup_styles()
        self._build_ui()
        self._bind_keys()
        self._render_theme()

    def _setup_styles(self) -> None:
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

    def _build_ui(self) -> None:
        self.root_wrap = ttk.Frame(self, padding=14)
        self.root_wrap.pack(fill="both", expand=True)

        top_bar = ttk.Frame(self.root_wrap)
        top_bar.pack(fill="x", pady=(0, 8))

        self.mode_btn = tk.Button(top_bar, text="DEG", command=self._toggle_angle_mode, relief="flat", font=("Segoe UI", 10, "bold"))
        self.mode_btn.pack(side="left")

        self.theme_btn = tk.Button(top_bar, text="Theme", command=self._toggle_theme, relief="flat", font=("Segoe UI", 10, "bold"))
        self.theme_btn.pack(side="right")

        display = ttk.Frame(self.root_wrap, padding=14)
        display.pack(fill="x", pady=(0, 10))

        self.history_var = tk.StringVar(value="")
        self.display_var = tk.StringVar(value="0")
        ttk.Label(display, textvariable=self.history_var, font=("Segoe UI", 10), anchor="e").pack(fill="x")
        ttk.Label(display, textvariable=self.display_var, font=("Segoe UI", 30, "bold"), anchor="e").pack(fill="x", pady=(6, 0))

        self.history_list = tk.Listbox(self.root_wrap, height=4, relief="flat", highlightthickness=0, activestyle="none", font=("Consolas", 10))
        self.history_list.pack(fill="x", pady=(0, 10))
        self.history_list.bind("<<ListboxSelect>>", self._use_history)

        keypad = tk.Frame(self.root_wrap)
        keypad.pack(fill="both", expand=True)

        rows = [
            [("AC", "clear", "action"), ("⌫", "back", "action"), ("(", "(", "action"), (")", ")", "action"), ("÷", "/", "op")],
            [("sin", "sin(", "action"), ("cos", "cos(", "action"), ("tan", "tan(", "action"), ("ln", "ln(", "action"), ("×", "*", "op")],
            [("log", "log(", "action"), ("√", "sqrt(", "action"), ("x²", "^2", "action"), ("xʸ", "^", "action"), ("−", "-", "op")],
            [("π", "pi", "action"), ("e", "e", "action"), ("Ans", "ans", "action"), ("±", "neg", "action"), ("+", "+", "op")],
            [("7", "7", "digit"), ("8", "8", "digit"), ("9", "9", "digit"), ("%", "%", "op"), ("=", "equals", "equal")],
            [("4", "4", "digit"), ("5", "5", "digit"), ("6", "6", "digit"), ("exp", "exp(", "action"), ("|x|", "abs(", "action")],
            [("1", "1", "digit"), ("2", "2", "digit"), ("3", "3", "digit"), ("0", "0", "digit"), (".", ".", "digit")],
        ]

        self.buttons: list[tuple[tk.Button, str]] = []
        for r, row in enumerate(rows):
            keypad.grid_rowconfigure(r, weight=1)
            for c, (label, token, kind) in enumerate(row):
                keypad.grid_columnconfigure(c, weight=1)
                b = tk.Button(
                    keypad,
                    text=label,
                    command=lambda t=token: self._press(t),
                    relief="flat",
                    borderwidth=0,
                    font=("Segoe UI", 13, "bold"),
                    cursor="hand2",
                )
                b.grid(row=r, column=c, sticky="nsew", padx=4, pady=4, ipady=11)
                self.buttons.append((b, kind))

    def _bind_keys(self) -> None:
        self.bind("<Key>", self._on_key)

    def _on_key(self, event: tk.Event) -> None:
        if event.keysym == "Return":
            self._press("equals")
            return
        if event.keysym == "BackSpace":
            self._press("back")
            return
        if event.keysym == "Escape":
            self._press("clear")
            return

        key = event.char
        if key in "0123456789.+-*/%^()":
            self._press(key)

    def _toggle_theme(self) -> None:
        self.palette = self.light if self.palette == self.dark else self.dark
        self._render_theme()

    def _toggle_angle_mode(self) -> None:
        self.degrees_mode = not self.degrees_mode
        self.mode_btn.configure(text="DEG" if self.degrees_mode else "RAD")

    def _render_theme(self) -> None:
        p = self.palette
        self.configure(bg=p.bg)
        self.root_wrap.configure(style="Root.TFrame")
        self.style.configure("Root.TFrame", background=p.bg)
        self.style.configure("TFrame", background=p.bg)
        self.style.configure("TLabel", background=p.panel, foreground=p.text)

        self.mode_btn.configure(bg=p.action, fg=p.text, activebackground=p.op)
        self.theme_btn.configure(bg=p.action, fg=p.text, activebackground=p.op)
        self.history_list.configure(bg=p.panel_2, fg=p.muted, selectbackground=p.op, selectforeground="white")

        for button, kind in self.buttons:
            color = p.digit
            if kind == "op":
                color = p.op
            elif kind == "action":
                color = p.action
            elif kind == "equal":
                color = p.equal
            button.configure(bg=color, fg=p.text, activebackground=p.panel_2, activeforeground=p.text)

    def _format_number(self, value: float) -> str:
        if math.isinf(value) or math.isnan(value):
            return "Error"
        return f"{round(value, 10):g}"

    def _press(self, token: str) -> None:
        if token == "clear":
            self.current_expression = ""
            self.display_var.set("0")
            self.history_var.set("")
            return
        if token == "back":
            self.current_expression = self.current_expression[:-1]
            self.display_var.set(self.current_expression or "0")
            return
        if token == "equals":
            self._evaluate_current()
            return
        if token == "neg":
            self.current_expression = f"(-({self.current_expression or '0'}))"
        elif token == "^2":
            base = self.current_expression or "0"
            self.current_expression = f"({base})^2"
        elif token == "ans":
            self.current_expression += self._format_number(self.last_answer)
        else:
            self.current_expression += token

        self.display_var.set(self.current_expression or "0")

    def _evaluate_current(self) -> None:
        evaluator = SafeEvaluator(degrees_mode=self.degrees_mode)
        expr = self.current_expression or "0"
        try:
            evaluator_answer = evaluator.evaluate(expr.replace("ans", self._format_number(self.last_answer)))
            formatted = self._format_number(evaluator_answer)
            if formatted == "Error":
                raise ValueError("Numeric error")
            self.last_answer = evaluator_answer
            self._append_history(expr, formatted)
            self.current_expression = formatted
            self.history_var.set(expr)
            self.display_var.set(formatted)
        except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
            self.display_var.set("Error")

    def _append_history(self, expression: str, result: str) -> None:
        entry = f"{expression} = {result}"
        self.history_entries.insert(0, entry)
        self.history_entries = self.history_entries[:6]
        self.history_list.delete(0, tk.END)
        for item in self.history_entries:
            self.history_list.insert(tk.END, item)

    def _use_history(self, _event: tk.Event) -> None:
        selection = self.history_list.curselection()
        if not selection:
            return
        text = self.history_list.get(selection[0])
        expression = text.split("=")[0].strip()
        self.current_expression = expression
        self.display_var.set(expression)


if __name__ == "__main__":
    app = ModernCalculator()
    app.mainloop()
