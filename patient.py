from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from appointments import search_filter_appointments
from appointment_ui import populate_tree
from ui_helpers import COLORS, build_header, clear_tree, configure_columns

if TYPE_CHECKING:
    from app import App


class PatientDashboard(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app

        build_header(
            self,
            f"My Appointments · {app.current_user['username']}",
            app.logout,
        )

        card = tk.Frame(self, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="My Appointments", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")
        tk.Label(card, text="Refresh to see the latest schedule updates.", bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 12))

        filter_row = tk.Frame(card, bg=COLORS["surface"])
        filter_row.pack(anchor="w", pady=(6, 10))

        tk.Label(
            filter_row,
            text="Filter Status:",
            bg=COLORS["surface"],
            fg=COLORS["text"]
        ).pack(side="left", padx=(0,5))

        self.status_filter = ttk.Combobox(
            filter_row,
            values=["All", "Scheduled", "Completed", "Cancelled"],
            state="readonly",
            width=15
        )

        self.status_filter.set("All")
        self.status_filter.pack(side="left")
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        ttk.Button(
            filter_row,
            text="Apply",
            command=self.refresh
        ).pack(side="left", padx=5)

        self.tree = ttk.Treeview(card, height=16)
        configure_columns(
            self.tree,
            [
                ("dt", "Date / Time", 180),
                ("doctor", "Doctor", 220),
                ("patient", "Patient", 220),
                ("status", "Status", 140),
            ],
        )
        self.tree.pack(fill="both", expand=True)

        ttk.Button(card, text="Refresh", style="Secondary.TButton", command=self.refresh).pack(anchor="w", pady=(12, 0))
        self.refresh()

    def refresh(self) -> None:
        status = self.status_filter.get().strip()

        appointments = search_filter_appointments(
            term="",
            status=status,
            patient_user_id=self.app.current_user["id"],
        )

        populate_tree(
            self.tree,
            appointments,
            lambda row: (row[1], row[2], row[3], row[7])
        )
