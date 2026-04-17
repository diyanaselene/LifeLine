from __future__ import annotations

from tkinter import messagebox, ttk

from ui_helpers import clear_tree, split_datetime

APPOINTMENT_COLUMNS_FULL = [
    ("dt", "Date / Time", 170),
    ("doctor", "Doctor", 160),
    ("patient", "Patient", 160),
    ("assigned_to", "Assigned To", 130),
    ("status", "Status", 110),
]

APPOINTMENT_COLUMNS_BASIC = [
    ("dt", "Date / Time", 180),
    ("doctor", "Doctor", 180),
    ("patient", "Patient", 180),
    ("status", "Status", 120),
]


def get_selected_tree_id(tree: ttk.Treeview, *, message: str = "Select an appointment first.") -> int | None:
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select one", message)
        return None
    return int(selected[0])


def load_datetime_widget(field, dt_text: str) -> None:
    date_text, time_text = split_datetime(dt_text)
    field.set_datetime_parts(date_text, time_text)


def set_combo_values(combo: ttk.Combobox, values: list[str], *, select_first: bool = False) -> None:
    combo["values"] = values
    if select_first:
        combo.set(values[0] if values else "")


def populate_tree(tree: ttk.Treeview, rows: list[tuple], value_builder) -> None:
    clear_tree(tree)
    for row in rows:
        appt_id = row[0]
        tree.insert("", "end", iid=str(appt_id), values=value_builder(row))
