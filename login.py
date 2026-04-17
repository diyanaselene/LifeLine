from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING

from db import DEFAULT_ADMIN, verify_login
from ui_helpers import COLORS

if TYPE_CHECKING:
    from app import App


class LoginFrame(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app

        wrapper = tk.Frame(self, bg=COLORS["bg"])
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        brand = tk.Frame(wrapper, bg=COLORS["bg"])
        brand.pack(anchor="center", pady=(0, 14))
        tk.Label(brand, text="Life Line", font=("Segoe UI", 28, "bold"), bg=COLORS["bg"], fg=COLORS["text"]).pack()
        tk.Label(
            brand,
            text="Hospital Manager",
            font=("Segoe UI", 12),
            bg=COLORS["bg"],
            fg=COLORS["muted"],
        ).pack(pady=(4, 0))

        card = tk.Frame(wrapper, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=28, pady=28)
        card.pack()

        tk.Label(card, text="Sign in", font=("Segoe UI", 18, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).grid(row=0, column=0, columnspan=2, sticky="w")

        tk.Label(card, text="Username", bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w", pady=(0, 6))
        self.username_entry = ttk.Entry(card, width=30)
        self.username_entry.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 12))

        tk.Label(card, text="Password", bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=4, column=0, sticky="w", pady=(0, 6))
        self.password_entry = ttk.Entry(card, width=30, show="*")
        self.password_entry.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        self.password_entry.bind("<Return>", lambda _event: self.do_login())
        self.username_entry.bind("<Return>", lambda _event: self.do_login())

        ttk.Button(card, text="Login", command=self.do_login).grid(row=6, column=0, columnspan=2, sticky="ew")

        self.username_entry.focus_set()

    def do_login(self) -> None:
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Missing info", "Please enter username and password.")
            return

        user = verify_login(username, password)
        if user is None:
            messagebox.showerror("Login failed", "Invalid username or password.")
            return

        self.app.login_success(user)
