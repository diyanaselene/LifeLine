from __future__ import annotations

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from typing import TYPE_CHECKING

from appointment_ui import APPOINTMENT_COLUMNS_FULL, get_selected_tree_id, load_datetime_widget, populate_tree, set_combo_values
from appointments import delete_appointment, get_appointment_by_id, update_appointment, search_filter_appointments
from db import create_user, get_audit_logs
from ui_helpers import COLORS, ROLE_OPTIONS, build_header, configure_columns, parse_datetime, set_entry_text
from ui_widgets import DateTimeField
from user_service import get_patient_assignment_map

if TYPE_CHECKING:
    from app import App


class AdminDashboard(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app

        build_header(
            self,
            f"Admin Dashboard · {app.current_user['username']}",
            app.logout,
        )

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        tabs.add(AdminUsersTab(tabs, app), text="Users")
        tabs.add(AdminManageAppointmentsTab(tabs, app), text="Appointments")
        tabs.add(AdminLogsTab(tabs), text="Logs")


class AdminUsersTab(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=COLORS["bg"], padx=4, pady=10)
        self.app = app

        card = tk.Frame(self, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=20, pady=20)
        card.pack(fill="x", anchor="n")

        tk.Label(card, text="Create a new user", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")
        tk.Label(card, text="Add staff and patient accounts.", bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 16))

        form = tk.Frame(card, bg=COLORS["surface"])
        form.pack(anchor="w")

        for row, label in enumerate(["Username", "Password", "Role"]):
            tk.Label(form, text=label, width=14, anchor="w", bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=row, column=0, padx=(0, 12), pady=6, sticky="w")

        self.username_entry = ttk.Entry(form, width=32)
        self.password_entry = ttk.Entry(form, width=32, show="*")
        self.role_combo = ttk.Combobox(form, values=ROLE_OPTIONS, state="readonly", width=29)
        self.role_combo.set("patient")

        self.username_entry.grid(row=0, column=1, pady=6, sticky="w")
        self.password_entry.grid(row=1, column=1, pady=6, sticky="w")
        self.role_combo.grid(row=2, column=1, pady=6, sticky="w")

        ttk.Button(card, text="Create User", command=self.do_create_user).pack(anchor="w", pady=(16, 0))

    def do_create_user(self) -> None:
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_combo.get().strip()

        if not username or not password or role not in ROLE_OPTIONS:
            messagebox.showwarning("Invalid", "Please fill all fields correctly.")
            return

        try:
            create_user(username, password, role, actor_user=self.app.current_user)
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "That username already exists.")
            return
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))
            return

        messagebox.showinfo("Success", f"User '{username}' created as {role}.")
        set_entry_text(self.username_entry, "")
        set_entry_text(self.password_entry, "")
        self.role_combo.set("patient")


class AdminManageAppointmentsTab(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent, bg=COLORS["bg"], padx=4, pady=10)
        self.app = app
        self.selected_appt_id: int | None = None
        self.patient_map: dict[str, int] = {}

        top = tk.Frame(self, bg=COLORS["bg"])
        top.pack(fill="both", expand=True)
        top.grid_columnconfigure(0, weight=3)
        top.grid_columnconfigure(1, weight=2)

        left = tk.Frame(top, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        right = tk.Frame(top, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(left, text="All appointments", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")
        tk.Label(left, text="Select a record to edit.", bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 12))

        filter_row = tk.Frame(left, bg=COLORS["surface"])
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

        search_row = tk.Frame(left, bg=COLORS["surface"])
        search_row.pack(anchor="w", pady=(6, 10), fill="x")

        tk.Label(
            search_row,
            text="Search:",
            bg=COLORS["surface"],
            fg=COLORS["text"]
        ).pack(side="left", padx=(0, 5))

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(search_row, textvariable=self.search_var, width=28)
        search_entry.pack(side="left", padx=(0, 6))
        search_entry.bind("<KeyRelease>", lambda e: self.refresh())

        ttk.Button(
            search_row,
            text="Search",
            command=self.refresh
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            search_row,
            text="Clear",
            command=self.clear_search
        ).pack(side="left")

        ttk.Button(
            filter_row,
            text="Apply",
            command=self.refresh
        ).pack(side="left", padx=5)

        self.tree = ttk.Treeview(left, height=15)
        configure_columns(self.tree, APPOINTMENT_COLUMNS_FULL)
        self.tree.pack(fill="both", expand=True)

        button_row = tk.Frame(left, bg=COLORS["surface"])
        button_row.pack(anchor="w", pady=(12, 0))
        ttk.Button(button_row, text="Refresh", style="Secondary.TButton", command=self.refresh).pack(side="left", padx=(0, 8))
        ttk.Button(button_row, text="Load Selected", style="Secondary.TButton", command=self.load_selected).pack(side="left")

        tk.Label(right, text="Appointment details", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")

        form = tk.Frame(right, bg=COLORS["surface"])
        form.pack(anchor="w", fill="x")

        labels = ["Date & time", "Doctor", "Patient", "Assign to patient"]
        for i, label in enumerate(labels):
            tk.Label(form, text=label, bg=COLORS["surface"], fg=COLORS["text"], font=("Segoe UI", 10, "bold")).grid(row=i, column=0, sticky="w", pady=7)

        self.dt_field = DateTimeField(form)
        self.doctor_entry = ttk.Entry(form, width=30)
        self.patient_entry = ttk.Entry(form, width=30)
        self.user_combo = ttk.Combobox(form, state="readonly", width=27)

        self.dt_field.grid(row=0, column=1, sticky="w", pady=7)
        self.doctor_entry.grid(row=1, column=1, sticky="w", pady=7)
        self.patient_entry.grid(row=2, column=1, sticky="w", pady=7)
        self.user_combo.grid(row=3, column=1, sticky="w", pady=7)

        actions = tk.Frame(right, bg=COLORS["surface"])
        actions.pack(anchor="w", pady=(18, 0))
        ttk.Button(actions, text="Save Changes", command=self.save_changes).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Delete Selected", style="Danger.TButton", command=self.delete_selected).pack(side="left")

        self.refresh_users()
        self.refresh()

    def clear_search(self) -> None:
        self.search_var.set("")
        self.refresh()

    def refresh_users(self) -> None:
        self.patient_map = get_patient_assignment_map()
        set_combo_values(self.user_combo, list(self.patient_map), select_first=True)

    def refresh(self) -> None:
        search_term = self.search_var.get().strip()
        status = self.status_filter.get().strip()

        appointments = search_filter_appointments(
            term=search_term,
            status=status,
        )

        populate_tree(
            self.tree,
            appointments,
            lambda row: (row[1], row[2], row[3], row[4], row[7])
        )
        self.selected_appt_id = None

    def load_selected(self) -> None:
        appt_id = get_selected_tree_id(self.tree)
        if appt_id is None:
            return

        self.selected_appt_id = appt_id
        dt_text, doctor_name, patient_name, assigned_username, _status = self.tree.item(str(appt_id), "values")
        load_datetime_widget(self.dt_field, dt_text)
        set_entry_text(self.doctor_entry, doctor_name)
        set_entry_text(self.patient_entry, patient_name)

        for label in self.patient_map:
            if label.startswith(f"{assigned_username} "):
                self.user_combo.set(label)
                break

    def save_changes(self) -> None:
        if self.selected_appt_id is None:
            messagebox.showwarning("No selection", "Click 'Load Selected' first.")
            return

        doctor_name = self.doctor_entry.get().strip()
        patient_name = self.patient_entry.get().strip()
        patient_id = self.patient_map.get(self.user_combo.get().strip())
        if not doctor_name or not patient_name or patient_id is None:
            messagebox.showwarning("Missing", "Fill in all fields.")
            return

        try:
            appointment_dt = parse_datetime(self.dt_field.get_date(), self.dt_field.get_time())
        except ValueError:
            messagebox.showerror("Invalid date/time", "Pick a valid date and time.")
            return

        existing = get_appointment_by_id(self.selected_appt_id)
        if existing is None:
            messagebox.showerror("Missing", "Appointment could not be found.")
            return

        update_appointment(
            appt_id=self.selected_appt_id,
            appt_datetime=appointment_dt.strftime("%Y-%m-%d %H:%M"),
            doctor_name=doctor_name,
            patient_name=patient_name,
            doctor_user_id=existing[4],
            patient_user_id=patient_id,
            status=existing[6],
            actor_user=self.app.current_user,
        )
        messagebox.showinfo("Saved", "Appointment updated.")
        self.refresh()

    def delete_selected(self) -> None:
        appt_id = get_selected_tree_id(self.tree)
        if appt_id is None:
            return

        if not messagebox.askyesno("Confirm", "Delete this appointment?"):
            return

        delete_appointment(appt_id, actor_user=self.app.current_user)
        messagebox.showinfo("Deleted", "Appointment deleted.")
        self.refresh()


class AdminLogsTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS["bg"], padx=4, pady=10)

        card = tk.Frame(self, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=16)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="System audit log", font=("Segoe UI", 14, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w")

        columns = [
            ("time", "Time", 150),
            ("actor", "User", 120),
            ("role", "Role", 80),
            ("action", "Action", 90),
            ("entity", "Entity", 110),
            ("entity_id", "Record ID", 80),
            ("details", "Details", 520),
        ]

        self.tree = ttk.Treeview(card, height=18)
        configure_columns(self.tree, columns)
        self.tree.pack(fill="both", expand=True)

        ttk.Button(card, text="Refresh Logs", style="Secondary.TButton", command=self.refresh).pack(anchor="w", pady=(12, 0))

        self.refresh()

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in get_audit_logs():
            log_id, event_time, actor_username, actor_role, action_type, entity_type, entity_id, details = row
            self.tree.insert(
                "",
                "end",
                iid=str(log_id),
                values=(event_time, actor_username, actor_role, action_type, entity_type, entity_id, details),
            )