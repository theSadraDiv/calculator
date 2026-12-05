import tkinter as tk
from tkinter import ttk, messagebox

from evaluator import evaluate
from history import History
from memory import Memory

RELEASE = 1

PALETTES = {
    1: {"bg": "#F1F3F6", "panel": "#FFFFFF", "display": "#FFFFFF", "text": "#20242B",
        "muted": "#78818D", "accent": "#3478F6", "key": "#E7EBF1", "operator": "#DCE7FA",
        "danger": "#FCE5E7", "danger_text": "#B42335"},
    2: {"bg": "#EAF0F8", "panel": "#FFFFFF", "display": "#17263D", "text": "#F7FAFF",
        "muted": "#A8B7CC", "accent": "#54A2FF", "key": "#F1F5FA", "operator": "#DCEBFF",
        "danger": "#FDE7E7", "danger_text": "#B42335"},
    3: {"bg": "#10151D", "panel": "#19212D", "display": "#0B1017", "text": "#EAF0F8",
        "muted": "#8391A5", "accent": "#65B7FF", "key": "#202B39", "operator": "#263A50",
        "danger": "#492B35", "danger_text": "#FF9DAE"},
    4: {"bg": "#111720", "panel": "#1A2431", "display": "#0B111A", "text": "#ECF2FA",
        "muted": "#8A9AAF", "accent": "#69C4B0", "key": "#243141", "operator": "#29443F",
        "danger": "#4A3037", "danger_text": "#FF9DAE"},
    5: {"bg": "#0E1117", "panel": "#171D27", "display": "#111824", "text": "#F3F6FC",
        "muted": "#8793A5", "accent": "#8AB4FF", "key": "#202A38", "operator": "#293B54",
        "danger": "#482D37", "danger_text": "#FF9EAE"},
}

class CalculatorApp:
    def __init__(self, root):
        self.root = root
        self.colors = PALETTES[RELEASE]
        self.root.title("Calculator")
        self.root.geometry(self.window_size())
        self.root.minsize(350, 540)
        self.root.configure(bg=self.colors["bg"])
        self.expression = tk.StringVar(value="0")
        self.preview = tk.StringVar(value="")
        self.status = tk.StringVar(value="READY")
        self.angle_mode = tk.StringVar(value="DEG")
        self.history = History()
        self.memory = Memory()
        self.just_calculated = False
        self._build()
        self._bind_keys()

    def window_size(self):
        return {1: "340x520", 2: "390x610", 3: "470x700", 4: "780x680", 5: "470x720"}[RELEASE]

    def _build(self):
        if RELEASE == 1:
            self._build_classic()
        elif RELEASE == 2:
            self._build_everyday()
        elif RELEASE == 3:
            self._build_scientific()
        elif RELEASE == 4:
            self._build_workspace()
        else:
            self._build_premium()

    def _label(self, parent, text, color=None, size=9, bold=False, **kwargs):
        return tk.Label(parent, text=text, bg=kwargs.pop("bg", self.colors["bg"]),
                        fg=color or self.colors["text"],
                        font=("Segoe UI", size, "bold" if bold else "normal"), **kwargs)

    def _button(self, parent, label, command, kind="number", **grid_options):
        c = self.colors
        if kind == "accent":
            bg, fg = c["accent"], "#101820"
        elif kind == "operator":
            bg, fg = c["operator"], c["accent"]
        elif kind == "danger":
            bg, fg = c["danger"], c["danger_text"]
        elif kind == "function":
            bg, fg = c["panel"], c["muted"]
        else:
            bg, fg = c["key"], c["text"]
        button = tk.Button(parent, text=label, command=command, bg=bg, fg=fg,
                           activebackground=bg, activeforeground=fg, relief="flat",
                           bd=0, font=("Segoe UI", 11, "bold" if kind != "number" else "normal"),
                           cursor="hand2", takefocus=True)
        button.grid(sticky="nsew", padx=3, pady=3, ipadx=2, ipady=8, **grid_options)
        return button

    def _display(self, parent, dark=False):
        c = self.colors
        frame = tk.Frame(parent, bg=c["display"], padx=16, pady=15)
        frame.pack(fill="x", pady=(0, 12))
        self._label(frame, "CALCULATOR" if RELEASE == 1 else "EXPRESSION",
                    c["muted"], 8, True, bg=c["display"]).pack(anchor="w")
        tk.Label(frame, textvariable=self.expression, bg=c["display"], fg=c["text"],
                 font=("Segoe UI", 27 if RELEASE != 1 else 25), anchor="e",
                 justify="right", height=2).pack(fill="x", pady=(5, 0))
        if RELEASE >= 2:
            tk.Label(frame, textvariable=self.preview, bg=c["display"], fg=c["accent"],
                     font=("Segoe UI", 10), anchor="e").pack(fill="x")

    def _build_classic(self):
        outer = tk.Frame(self.root, bg=self.colors["bg"], padx=14, pady=14)
        outer.pack(fill="both", expand=True)
        self._label(outer, "CALCULATOR", self.colors["muted"], 9, True).pack(anchor="w", pady=(0, 10))
        self._display(outer)
        grid = tk.Frame(outer, bg=self.colors["bg"])
        grid.pack(fill="both", expand=True)
        for r in range(5): grid.rowconfigure(r, weight=1)
        for col in range(4): grid.columnconfigure(col, weight=1)
        rows = [["AC", "⌫", "÷", "×"], ["7", "8", "9", "−"],
                ["4", "5", "6", "+"], ["1", "2", "3", "="], ["0", ".", "=", "="]]
        for r, row in enumerate(rows):
            for col, key in enumerate(row):
                if r == 4 and col == 2: continue
                if r == 4 and col == 3: continue
                if r == 3 and col == 3:
                    self._button(grid, "=", lambda: self.calculate(), "accent", row=r, column=col, rowspan=2)
                elif r == 4 and col == 0:
                    self._button(grid, "0", lambda: self.append("0"), "number", row=r, column=col, columnspan=2)
                elif r == 4 and col == 1:
                    continue
                else:
                    self._button(grid, key, lambda value=key: self.press(value),
                                 self._kind(key), row=r, column=col)

    def _build_everyday(self):
        outer = tk.Frame(self.root, bg=self.colors["bg"], padx=16, pady=16)
        outer.pack(fill="both", expand=True)
        top = tk.Frame(outer, bg=self.colors["bg"])
        top.pack(fill="x", pady=(0, 12))
        self._label(top, "EVERYDAY", self.colors["text"], 12, True).pack(side="left")
        self._label(top, "V 2.0", self.colors["muted"], 8, True).pack(side="right")
        self._display(outer, dark=True)
        grid = tk.Frame(outer, bg=self.colors["bg"])
        grid.pack(fill="both", expand=True)
        rows = [["(", ")", "%", "AC"], ["7", "8", "9", "÷"],
                ["4", "5", "6", "×"], ["1", "2", "3", "−"],
                ["0", ".", "±", "+"], ["^", "⌫", "=", "="]]
        for r in range(len(rows)): grid.rowconfigure(r, weight=1)
        for col in range(4): grid.columnconfigure(col, weight=1)
        for r, row in enumerate(rows):
            for col, key in enumerate(row):
                if r == 5 and col == 3: continue
                if r == 5 and col == 2:
                    self._button(grid, "=", self.calculate, "accent", row=r, column=col, columnspan=2)
                else:
                    self._button(grid, key, lambda value=key: self.press(value),
                                 self._kind(key), row=r, column=col)

    def _build_scientific(self):
        outer = tk.Frame(self.root, bg=self.colors["bg"], padx=16, pady=16)
        outer.pack(fill="both", expand=True)
        header = tk.Frame(outer, bg=self.colors["bg"])
        header.pack(fill="x", pady=(0, 12))
        self._label(header, "SCIENTIFIC", self.colors["text"], 12, True).pack(side="left")
        tk.Button(header, textvariable=self.angle_mode, command=self.toggle_angle,
                  bg=self.colors["panel"], fg=self.colors["accent"], relief="flat",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=5).pack(side="right")
        self._display(outer)
        grid = tk.Frame(outer, bg=self.colors["bg"])
        grid.pack(fill="both", expand=True)
        rows = [["sin", "cos", "tan", "(" , ")"],
                ["asin", "acos", "atan", "√", "x²"],
                ["ln", "log", "n!", "π", "e"],
                ["AC", "⌫", "%", "÷", "×"],
                ["7", "8", "9", "−", "1/x"],
                ["4", "5", "6", "+", "±"],
                ["1", "2", "3", "^", "="],
                ["0", ".", "=", "=", "="]]
        for r in range(8): grid.rowconfigure(r, weight=1)
        for col in range(5): grid.columnconfigure(col, weight=1)
        for r, row in enumerate(rows):
            for col, key in enumerate(row):
                if r == 7 and col in (2, 3, 4): continue
                if r == 7 and col == 0:
                    self._button(grid, "0", lambda: self.append("0"), "number",
                                 row=r, column=0, columnspan=2)
                elif r == 7 and col == 1:
                    continue
                elif r == 6 and col == 4:
                    self._button(grid, "=", self.calculate, "accent", row=6, column=4, rowspan=2)
                else:
                    self._button(grid, key, lambda value=key: self.press(value),
                                 self._kind(key), row=r, column=col)

    def _build_workspace(self):
        outer = tk.Frame(self.root, bg=self.colors["bg"], padx=16, pady=16)
        outer.pack(fill="both", expand=True)
        self._label(outer, "CALCULATION WORKSPACE", self.colors["text"], 12, True).pack(anchor="w", pady=(0, 12))
        body = tk.Frame(outer, bg=self.colors["bg"])
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg=self.colors["bg"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = tk.Frame(body, bg=self.colors["panel"], padx=12, pady=12, width=220)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self._display(left)
        mode_row = tk.Frame(left, bg=self.colors["bg"])
        mode_row.pack(fill="x", pady=(0, 8))
        tk.Button(mode_row, textvariable=self.angle_mode, command=self.toggle_angle,
                  bg=self.colors["panel"], fg=self.colors["accent"], relief="flat",
                  font=("Segoe UI", 8, "bold")).pack(side="left")
        for label, action in [("MC", self.memory.clear), ("MR", self.recall),
                              ("M+", self.memory_add), ("M−", self.memory_subtract)]:
            tk.Button(mode_row, text=label, command=action, bg=self.colors["panel"],
                      fg=self.colors["muted"], relief="flat", font=("Segoe UI", 8, "bold"),
                      padx=7).pack(side="left", padx=2)
        grid = tk.Frame(left, bg=self.colors["bg"])
        grid.pack(fill="both", expand=True)
        rows = [["sin", "cos", "tan", "(" , ")"],
                ["asin", "acos", "atan", "√", "x²"],
                ["ln", "log", "n!", "π", "e"],
                ["AC", "⌫", "%", "÷", "×"],
                ["7", "8", "9", "−", "1/x"],
                ["4", "5", "6", "+", "±"],
                ["1", "2", "3", "^", "="],
                ["0", ".", "=", "=", "="]]
        for r in range(8): grid.rowconfigure(r, weight=1)
        for col in range(5): grid.columnconfigure(col, weight=1)
        for r, row in enumerate(rows):
            for col, key in enumerate(row):
                if r == 7 and col in (2, 3, 4): continue
                if r == 7 and col == 0:
                    self._button(grid, "0", lambda: self.append("0"), "number",
                                 row=r, column=0, columnspan=2)
                elif r == 7 and col == 1:
                    continue
                elif r == 6 and col == 4:
                    self._button(grid, "=", self.calculate, "accent", row=6, column=4, rowspan=2)
                else:
                    self._button(grid, key, lambda value=key: self.press(value),
                                 self._kind(key), row=r, column=col)
        self._label(right, "HISTORY", self.colors["accent"], 9, True, bg=self.colors["panel"]).pack(anchor="w")
        self.history_list = tk.Listbox(right, bg=self.colors["panel"], fg=self.colors["text"],
                                       selectbackground=self.colors["operator"], relief="flat",
                                       font=("Consolas", 9), height=18)
        self.history_list.pack(fill="both", expand=True, pady=(8, 8))
        self.history_list.bind("<Double-Button-1>", self.load_history)
        tk.Button(right, text="CLEAR HISTORY", command=self.clear_history,
                  bg=self.colors["operator"], fg=self.colors["text"], relief="flat",
                  font=("Segoe UI", 8, "bold")).pack(fill="x")

    def _build_premium(self):
        outer = tk.Frame(self.root, bg=self.colors["bg"], padx=18, pady=18)
        outer.pack(fill="both", expand=True)
        header = tk.Frame(outer, bg=self.colors["bg"])
        header.pack(fill="x", pady=(0, 14))
        self._label(header, "CALC", self.colors["text"], 15, True).pack(side="left")
        self._label(header, "SCIENTIFIC  /  05", self.colors["muted"], 8, True).pack(side="right")
        self._display(outer)
        controls = tk.Frame(outer, bg=self.colors["bg"])
        controls.pack(fill="x", pady=(0, 8))
        tk.Button(controls, textvariable=self.angle_mode, command=self.toggle_angle,
                  bg=self.colors["panel"], fg=self.colors["accent"], relief="flat",
                  font=("Segoe UI", 8, "bold"), padx=10).pack(side="left")
        for label, action in [("MC", self.memory.clear), ("MR", self.recall),
                              ("M+", self.memory_add), ("M−", self.memory_subtract),
                              ("HISTORY", self.show_history)]:
            tk.Button(controls, text=label, command=action, bg=self.colors["bg"],
                      fg=self.colors["muted"], activeforeground=self.colors["accent"],
                      relief="flat", font=("Segoe UI", 8, "bold"), padx=6).pack(side="left", expand=True)
        grid = tk.Frame(outer, bg=self.colors["bg"])
        grid.pack(fill="both", expand=True)
        rows = [["sin", "cos", "tan", "(" , ")"],
                ["asin", "acos", "atan", "√", "x²"],
                ["ln", "log", "n!", "π", "e"],
                ["AC", "⌫", "%", "÷", "×"],
                ["7", "8", "9", "−", "1/x"],
                ["4", "5", "6", "+", "±"],
                ["1", "2", "3", "^", "="],
                ["0", ".", "=", "=", "="]]
        for r in range(8): grid.rowconfigure(r, weight=1)
        for col in range(5): grid.columnconfigure(col, weight=1)
        for r, row in enumerate(rows):
            for col, key in enumerate(row):
                if r == 7 and col in (2, 3, 4): continue
                if r == 7 and col == 0:
                    self._button(grid, "0", lambda: self.append("0"), "number",
                                 row=r, column=0, columnspan=2)
                elif r == 7 and col == 1:
                    continue
                elif r == 6 and col == 4:
                    self._button(grid, "=", self.calculate, "accent", row=6, column=4, rowspan=2)
                else:
                    self._button(grid, key, lambda value=key: self.press(value),
                                 self._kind(key), row=r, column=col)
        self._label(outer, "ENTER  CALCULATE     ESC  CLEAR     BACKSPACE  DELETE",
                    self.colors["muted"], 8, True).pack(pady=(10, 0))

    def _kind(self, key):
        if key == "=": return "accent"
        if key == "AC": return "danger"
        if key in ("÷", "×", "−", "+", "^", "%", "⌫", "(", ")"): return "operator"
        if key.isdigit() or key == ".": return "number"
        return "function"

    def press(self, key):
        if key == "AC": self.clear(); return
        if key == "⌫": self.backspace(); return
        if key == "=": self.calculate(); return
        if key == "±":
            current = self.expression.get()
            if current not in ("0", "Error"):
                self.expression.set(f"-({current})")
                self.update_preview()
            return
        replacements = {"÷": "/", "×": "*", "−": "-", "√": "sqrt(",
                        "x²": "^2", "1/x": "inv(", "n!": "factorial(",
                        "π": "pi"}
        if key in ("sin", "cos", "tan", "asin", "acos", "atan", "ln", "log"):
            key += "("
        else:
            key = replacements.get(key, key)
        self.append(key)

    def append(self, value):
        current = self.expression.get()
        if self.just_calculated:
            if value not in "+-*/^%)":
                current = ""
            self.just_calculated = False
        if current in ("0", "Error"):
            current = ""
        self.expression.set(current + value)
        self.update_preview()

    def clear(self):
        self.expression.set("0")
        self.preview.set("")
        self.status.set("READY")
        self.just_calculated = False

    def backspace(self):
        current = self.expression.get()
        if self.just_calculated or current == "Error":
            self.clear()
        else:
            self.expression.set(current[:-1] or "0")
            self.update_preview()

    def _evaluate(self, source):
        return evaluate(source, self.angle_mode.get()) if RELEASE >= 3 else evaluate(source)

    def calculate(self):
        source = self.expression.get().strip()
        if not source or source == "Error":
            return
        try:
            result = self._evaluate(source)
            shown = self.format_result(result)
            self.history.add(source, shown)
            self.expression.set(shown)
            self.preview.set("")
            self.status.set("CALCULATED")
            self.just_calculated = True
            if RELEASE == 4:
                self.refresh_history()
        except Exception as error:
            self.expression.set("Error")
            self.preview.set(str(error) if RELEASE >= 5 else "Invalid expression")
            self.status.set("CHECK EXPRESSION")
            self.just_calculated = True

    def update_preview(self):
        if RELEASE < 2:
            return
        try:
            result = self._evaluate(self.expression.get())
            self.preview.set("= " + self.format_result(result))
        except Exception:
            self.preview.set("")

    @staticmethod
    def format_result(value):
        if isinstance(value, int):
            return str(value)
        if float(value).is_integer() and abs(value) < 1e15:
            return str(int(value))
        return f"{value:.12g}"

    def toggle_angle(self):
        self.angle_mode.set("RAD" if self.angle_mode.get() == "DEG" else "DEG")
        self.update_preview()

    def _current_value(self):
        return self._evaluate(self.expression.get())

    def recall(self):
        self.expression.set(self.format_result(self.memory.recall()))
        self.just_calculated = True
        self.update_preview()

    def memory_add(self):
        try: self.memory.add(self._current_value())
        except Exception: self.status.set("NO VALID VALUE")

    def memory_subtract(self):
        try: self.memory.subtract(self._current_value())
        except Exception: self.status.set("NO VALID VALUE")

    def refresh_history(self):
        if hasattr(self, "history_list"):
            self.history_list.delete(0, "end")
            for item in self.history.items:
                self.history_list.insert("end", item)

    def load_history(self, _event=None):
        if not hasattr(self, "history_list"):
            return
        selected = self.history_list.curselection()
        if selected:
            self.expression.set(self.history_list.get(selected[0]).split(" = ", 1)[-1])
            self.just_calculated = True
            self.update_preview()

    def clear_history(self):
        self.history.clear()
        self.refresh_history()

    def show_history(self):
        window = tk.Toplevel(self.root)
        window.title("Calculation history")
        window.geometry("380x420")
        window.configure(bg=self.colors["bg"])
        listing = tk.Listbox(window, bg=self.colors["panel"], fg=self.colors["text"],
                             selectbackground=self.colors["operator"], relief="flat",
                             font=("Consolas", 10))
        listing.pack(fill="both", expand=True, padx=14, pady=14)
        for item in self.history.items:
            listing.insert("end", item)
        def load(_event=None):
            selected = listing.curselection()
            if selected:
                self.expression.set(listing.get(selected[0]).split(" = ", 1)[-1])
                window.destroy()
        listing.bind("<Double-Button-1>", load)
        tk.Button(window, text="Clear history",
                  command=lambda: (self.history.clear(), listing.delete(0, "end")),
                  bg=self.colors["danger"], fg=self.colors["danger_text"],
                  relief="flat").pack(pady=(0, 14))

    def _bind_keys(self):
        self.root.bind("<Key>", self.on_key)
        self.root.bind("<Return>", lambda _event: self.calculate())
        self.root.bind("<KP_Enter>", lambda _event: self.calculate())
        self.root.bind("<Escape>", lambda _event: self.clear())
        self.root.bind("<BackSpace>", lambda _event: self.backspace())

    def on_key(self, event):
        if event.char in "0123456789.+-*/()%^":
            self.append(event.char)


def main():
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
