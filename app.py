from __future__ import annotations

import tkinter as tk

from admin import AdminDashboard
from doctor import DoctorDashboard
from login import LoginFrame
from nurse import NurseDashboard
from patient import PatientDashboard
from ui_helpers import COLORS, init_app_style

import ctypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception as e:
    ctypes.windll.user32.SetProcessDPIAware()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Life Line - Hospital Manager")
        self.geometry("1400x800")
        self.minsize(1400, 800)
        self.configure(bg=COLORS["bg"])

        init_app_style(self)

        self.current_user: dict | None = None
        self.current_frame: tk.Frame | None = None

        self.show_login()

    def clear_current_frame(self) -> None:
        if self.current_frame is not None:
            self.current_frame.destroy()
            self.current_frame = None

    def show_login(self) -> None:
        self.current_user = None
        self.clear_current_frame()
        self.current_frame = LoginFrame(self, self)
        self.current_frame.pack(fill="both", expand=True)

    def login_success(self, user: dict) -> None:
        self.current_user = user
        self.show_dashboard()

    def logout(self) -> None:
        self.show_login()

    def show_dashboard(self) -> None:
        self.clear_current_frame()

        if self.current_user is None:
            self.show_login()
            return

        role = self.current_user.get("role")

        if role == "admin":
            self.current_frame = AdminDashboard(self, self)
        elif role == "doctor":
            self.current_frame = DoctorDashboard(self, self)
        elif role == "nurse":
            self.current_frame = NurseDashboard(self, self)
        elif role == "patient":
            self.current_frame = PatientDashboard(self, self)
        else:
            self.show_login()
            return

        self.current_frame.pack(fill="both", expand=True)