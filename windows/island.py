import json
import os
import sys
import tkinter as tk
from datetime import datetime
from pathlib import Path

APP_NAME = "Mini Island"
DATA_FILE = Path(__file__).with_name("island_data.json")
PILL_W = 280
PILL_H = 38
PANEL_W = 340
PANEL_H = 260
BG = "#111111"
BG2 = "#1b1b1b"
FG = "#f2f2f2"
MUTED = "#a8a8a8"
ACCENT = "#7dd3a8"
FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_SMALL = ("Segoe UI", 9)


def load_data():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"todos": ["Coba klik island untuk buka panel", "Tambah tugas dari kolom di bawah"]}


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def get_battery_text():
    # Best-effort on Windows without extra deps.
    try:
        if sys.platform.startswith("win"):
            import ctypes

            class SYSTEM_POWER_STATUS(ctypes.Structure):
                _fields_ = [
                    ("ACLineStatus", ctypes.c_byte),
                    ("BatteryFlag", ctypes.c_byte),
                    ("BatteryLifePercent", ctypes.c_byte),
                    ("SystemStatusFlag", ctypes.c_byte),
                    ("BatteryLifeTime", ctypes.c_ulong),
                    ("BatteryFullLifeTime", ctypes.c_ulong),
                ]

            status = SYSTEM_POWER_STATUS()
            if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
                pct = int(status.BatteryLifePercent)
                if 0 <= pct <= 100:
                    ac = status.ACLineStatus == 1
                    return f"{pct}%{' AC' if ac else ''}"
    except Exception:
        pass
    return "PC"


class IslandApp:
    def __init__(self, root):
        self.root = root
        self.data = load_data()
        self.expanded = False
        self.root.title(APP_NAME)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=BG)
        # Transparent-ish edges on Windows: use a color key for corners by keeping shape simple.
        self.root.resizable(False, False)

        self.container = tk.Frame(self.root, bg=BG, highlightthickness=0)
        self.container.pack(fill="both", expand=True)

        self.pill = tk.Frame(self.container, bg=BG, height=PILL_H, width=PANEL_W)
        self.pill.pack(fill="x")
        self.pill.pack_propagate(False)

        self.left_label = tk.Label(
            self.pill, text="● Island", fg=ACCENT, bg=BG, font=FONT_BOLD, anchor="w"
        )
        self.left_label.pack(side="left", padx=(14, 8))

        self.center_label = tk.Label(
            self.pill, text="", fg=FG, bg=BG, font=FONT, anchor="center"
        )
        self.center_label.pack(side="left", expand=True)

        self.right_label = tk.Label(
            self.pill, text="", fg=MUTED, bg=BG, font=FONT_SMALL, anchor="e"
        )
        self.right_label.pack(side="right", padx=(8, 14))

        for w in (self.pill, self.left_label, self.center_label, self.right_label):
            w.bind("<Button-1>", self.toggle)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.panel = tk.Frame(self.container, bg=BG2, height=PANEL_H, width=PANEL_W)
        # panel packed only when expanded

        header = tk.Frame(self.panel, bg=BG2)
        header.pack(fill="x", padx=14, pady=(12, 6))
        tk.Label(header, text="Quick panel", fg=FG, bg=BG2, font=FONT_BOLD).pack(side="left")
        tk.Label(header, text="Esc untuk keluar", fg=MUTED, bg=BG2, font=FONT_SMALL).pack(
            side="right"
        )

        info = tk.Frame(self.panel, bg=BG2)
        info.pack(fill="x", padx=14, pady=(0, 8))
        self.info_label = tk.Label(
            info,
            text="",
            fg=MUTED,
            bg=BG2,
            font=FONT_SMALL,
            justify="left",
            anchor="w",
        )
        self.info_label.pack(fill="x")

        tk.Label(
            self.panel, text="To-do", fg=FG, bg=BG2, font=FONT_BOLD, anchor="w"
        ).pack(fill="x", padx=14, pady=(4, 4))

        list_frame = tk.Frame(self.panel, bg=BG2)
        list_frame.pack(fill="both", expand=True, padx=14)
        self.todo_list = tk.Listbox(
            list_frame,
            bg="#151515",
            fg=FG,
            selectbackground="#2b6b57",
            selectforeground=FG,
            highlightthickness=0,
            borderwidth=0,
            font=FONT_SMALL,
            activestyle="none",
            height=5,
        )
        self.todo_list.pack(side="left", fill="both", expand=True)
        scrollbar = tk.Scrollbar(list_frame, command=self.todo_list.yview)
        scrollbar.pack(side="right", fill="y")
        self.todo_list.config(yscrollcommand=scrollbar.set)

        entry_row = tk.Frame(self.panel, bg=BG2)
        entry_row.pack(fill="x", padx=14, pady=(8, 12))
        self.entry = tk.Entry(
            entry_row,
            bg="#151515",
            fg=FG,
            insertbackground=FG,
            highlightthickness=1,
            highlightbackground="#333333",
            highlightcolor=ACCENT,
            borderwidth=0,
            font=FONT_SMALL,
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.entry.bind("<Return>", lambda e: self.add_todo())

        add_btn = tk.Button(
            entry_row,
            text="Tambah",
            command=self.add_todo,
            bg=ACCENT,
            fg="#0f1a15",
            activebackground="#98e2bf",
            activeforeground="#0f1a15",
            borderwidth=0,
            font=FONT_SMALL,
            padx=10,
            pady=4,
        )
        add_btn.pack(side="left", padx=(8, 0))

        del_btn = tk.Button(
            entry_row,
            text="Hapus",
            command=self.delete_selected,
            bg="#333333",
            fg=FG,
            activebackground="#444444",
            activeforeground=FG,
            borderwidth=0,
            font=FONT_SMALL,
            padx=10,
            pady=4,
        )
        del_btn.pack(side="left", padx=(8, 0))

        self.refresh_todos()
        self.tick()
        self.position_window()
        self.root.bind("<FocusOut>", self._on_focus_out)

    def position_window(self):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        w = PANEL_W
        h = PILL_H + (PANEL_H if self.expanded else 0)
        x = (sw - w) // 2
        y = 8
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def toggle(self, _event=None):
        self.expanded = not self.expanded
        if self.expanded:
            self.panel.pack(fill="both", expand=True)
            self.info_label.config(
                text=(
                    f"Tanggal: {datetime.now().strftime('%A, %d %B %Y')}\n"
                    f"Status: {get_battery_text()}  |  Data: {DATA_FILE.name}\n"
                    "Tip: ini prototipe Mini Island (mirip konsep Poni)."
                )
            )
            self.root.after(50, lambda: self.entry.focus_set())
        else:
            self.panel.pack_forget()
        self.position_window()

    def _on_focus_out(self, _event=None):
        # Collapse when user clicks elsewhere, but keep it gentle.
        # Check if focus moved to one of our own widgets.
        try:
            focused = self.root.focus_displayof()
            if focused is None:
                return
            # If focus is outside this toplevel, collapse.
            widget = self.root.focus_get()
            if widget is None and self.expanded:
                # clicked outside app window
                self.expanded = False
                self.panel.pack_forget()
                self.position_window()
        except Exception:
            pass

    def refresh_todos(self):
        self.todo_list.delete(0, tk.END)
        for item in self.data.get("todos", []):
            self.todo_list.insert(tk.END, f"  {item}")

    def add_todo(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.data.setdefault("todos", []).append(text)
        save_data(self.data)
        self.entry.delete(0, tk.END)
        self.refresh_todos()
        self.todo_list.see(tk.END)

    def delete_selected(self):
        sel = self.todo_list.curselection()
        if not sel:
            return
        idx = sel[0]
        todos = self.data.get("todos", [])
        if 0 <= idx < len(todos):
            todos.pop(idx)
            save_data(self.data)
            self.refresh_todos()

    def tick(self):
        now = datetime.now()
        self.center_label.config(text=now.strftime("%H:%M"))
        self.right_label.config(text=now.strftime("%d %b"))
        # refresh battery occasionally by piggybacking on tick
        if now.second % 30 == 0:
            pass
        self.root.after(1000, self.tick)


def main():
    # High DPI awareness on Windows for crisp text.
    try:
        if sys.platform.startswith("win"):
            import ctypes

            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

    root = tk.Tk()
    # small hack to make background uniform
    root.configure(bg=BG)
    app = IslandApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
