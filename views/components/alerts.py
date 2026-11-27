from tkinter import messagebox
import customtkinter as ctk


class Alerts:
    """Utilidad unificada de diálogos y confirmaciones visuales."""

    @staticmethod
    def show_info(title: str, message: str, parent=None):
        messagebox.showinfo(title, message, parent=parent)

    @staticmethod
    def show_error(title: str, message: str, parent=None):
        messagebox.showerror(title, message, parent=parent)

    @staticmethod
    def show_warning(title: str, message: str, parent=None):
        messagebox.showwarning(title, message, parent=parent)

    @staticmethod
    def confirm(title: str, message: str, parent=None) -> bool:
        return messagebox.askyesno(title, message, parent=parent)
