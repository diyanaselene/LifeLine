from __future__ import annotations

from datetime import datetime
import tkinter as tk
from tkinter import ttk

DATETIME_FORMAT = "%Y-%m-%d %H:%M"
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M"
STATUS_OPTIONS = ["Scheduled", "Completed", "Cancelled"]
ROLE_OPTIONS = ["admin", "doctor", "nurse", "patient"]
DEFAULT_FONT = ("Segoe UI", 18, "bold")
SECTION_FONT = ("Segoe UI", 11, "bold")
TEXT_FONT = ("Segoe UI", 10)
SMALL_FONT = ("Segoe UI", 9)

COLORS = {
    "bg": "#f4f7fb",
    "surface": "#ffffff",
    "surface_alt": "#eef3f8",
    "primary": "#1f6feb",
    "primary_dark": "#1a5fd0",
    "accent": "#0f766e",
    "text": "#1f2937",
    "muted": "#6b7280",
    "border": "#d7e0ea",
    "danger": "#c2410c",
}


def init_app_style(root: tk.Misc) -> None:
    root.configure(bg=COLORS["bg"])
    style = ttk.Style(root)

    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure("App.TFrame", background=COLORS["bg"])
    style.configure("Card.TFrame", background=COLORS["surface"], relief="flat")
    style.configure("Header.TFrame", background=COLORS["surface"])
    style.configure("App.TLabel", background=COLORS["surface"], foreground=COLORS["text"], font=TEXT_FONT)
    style.configure("Muted.TLabel", background=COLORS["surface"], foreground=COLORS["muted"], font=SMALL_FONT)
    style.configure("Title.TLabel", background=COLORS["surface"], foreground=COLORS["text"], font=DEFAULT_FONT)
    style.configure("Section.TLabel", background=COLORS["surface"], foreground=COLORS["text"], font=SECTION_FONT)
    style.configure(
        "TButton",
        font=TEXT_FONT,
        padding=(12, 7),
        borderwidth=0,
        focusthickness=0,
    )
    style.map(
        "TButton",
        background=[("active", COLORS["primary_dark"]), ("!disabled", COLORS["primary"])],
        foreground=[("!disabled", "white")],
    )
    style.configure("Secondary.TButton", font=TEXT_FONT, padding=(12, 7))
    style.map(
        "Secondary.TButton",
        background=[("active", "#dde6f0"), ("!disabled", COLORS["surface_alt"])],
        foreground=[("!disabled", COLORS["text"])],
    )
    style.configure("Tertiary.TButton", font=TEXT_FONT, padding=(4, 4))
    style.map(
        "Tertiary.TButton",
        background=[("active", "#dde6f0"), ("!disabled", COLORS["surface_alt"])],
        foreground=[("!disabled", COLORS["text"])],
    )
    style.configure("Danger.TButton", font=TEXT_FONT, padding=(12, 7))
    style.map(
        "Danger.TButton",
        background=[("active", "#b45309"), ("!disabled", COLORS["danger"])],
        foreground=[("!disabled", "white")],
    )
    style.configure(
        "TEntry",
        fieldbackground="white",
        bordercolor=COLORS["border"],
        lightcolor=COLORS["border"],
        darkcolor=COLORS["border"],
        padding=6,
    )
    style.configure(
        "TCombobox",
        fieldbackground="white",
        padding=5,
        arrowsize=14,
    )
    style.configure(
        "TNotebook",
        background=COLORS["bg"],
        borderwidth=0,
        tabmargins=(0, 6, 0, 0),
    )
    style.configure(
        "TNotebook.Tab",
        padding=(14, 8),
        background="#dfe7f1",
        foreground=COLORS["text"],
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLORS["surface"]), ("active", "#e9eef5")],
    )
    style.configure(
        "Treeview",
        background="white",
        fieldbackground="white",
        foreground=COLORS["text"],
        rowheight=30,
        bordercolor=COLORS["border"],
        font=TEXT_FONT,
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["surface_alt"],
        foreground=COLORS["text"],
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        padding=(8, 8),
    )
    style.map("Treeview", background=[("selected", "#d9e9ff")], foreground=[("selected", COLORS["text"])])


def build_header(parent: tk.Widget, title: str, logout_command) -> tk.Frame:
    header = tk.Frame(parent, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"])
    header.pack(fill="x", pady=(0, 14))

    inner = tk.Frame(header, bg=COLORS["surface"], padx=20, pady=16)
    inner.pack(fill="x")

    text_wrap = tk.Frame(inner, bg=COLORS["surface"])
    text_wrap.pack(side="left", fill="x", expand=True)

    tk.Label(text_wrap, text=title, font=DEFAULT_FONT, bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")\

    ttk.Button(inner, text="Logout", command=logout_command, style="Secondary.TButton").pack(side="right")
    return header


def create_card(parent: tk.Widget, *, padding: int = 16) -> tk.Frame:
    outer = tk.Frame(parent, bg=COLORS["bg"])
    card = tk.Frame(outer, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=padding, pady=padding)
    card.pack(fill="both", expand=True)
    return outer, card


def clear_tree(tree: ttk.Treeview) -> None:
    for item in tree.get_children():
        tree.delete(item)


def parse_datetime(date_text: str, time_text: str) -> datetime:
    return datetime.strptime(f"{date_text.strip()} {time_text.strip()}", DATETIME_FORMAT)


def split_datetime(datetime_text: str) -> tuple[str, str]:
    dt = datetime.strptime(datetime_text, DATETIME_FORMAT)
    return dt.strftime(DATE_FORMAT), dt.strftime(TIME_FORMAT)


def set_entry_text(entry: tk.Entry | ttk.Entry, value: str) -> None:
    state = str(entry.cget("state"))
    if state == "readonly":
        entry.configure(state="normal")
    entry.delete(0, tk.END)
    entry.insert(0, value)
    if state == "readonly":
        entry.configure(state="readonly")


def configure_columns(tree: ttk.Treeview, columns: list[tuple[str, str, int]]) -> None:
    tree["columns"] = [name for name, _label, _width in columns]
    tree["show"] = "headings"
    for name, label, width in columns:
        tree.heading(name, text=label)
        tree.column(name, width=width, anchor="w")


def make_labeled_field(parent: tk.Widget, text: str, row: int, column: int = 0) -> ttk.Label:
    label = ttk.Label(parent, text=text, style="App.TLabel")
    label.grid(row=row, column=column, sticky="w", padx=(0, 8), pady=6)
    return label
