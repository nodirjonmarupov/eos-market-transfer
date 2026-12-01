# app/gui/status.py
import tkinter as tk
from app.processing.models import TransferSession


class StatusReport:
    def __init__(self, parent, session: TransferSession):
        self.window = tk.Toplevel(parent)
        self.window.title("Transfer Natijasi")
        self.window.geometry("350x400")
        self._build(session)

    def _build(self, session: TransferSession):
        # Umumiy natija
        tk.Label(
            self.window,
            text="📊 Transfer Natijasi",
            font=("Arial", 13, "bold")
        ).pack(pady=10)

        tk.Label(
            self.window,
            text=f"✅ Bajarildi: {session.transferred}",
            fg="green"
        ).pack()

        tk.Label(
            self.window,
            text=f"❌ Xato: {session.failed}",
            fg="red"
        ).pack()

        tk.Label(
            self.window,
            text=f"📦 Jami: {session.total}"
        ).pack(pady=5)

        # Xato bo'lgan mahsulotlar
        errors = [p for p in session.products if not p.is_valid]
        if errors:
            tk.Label(
                self.window,
                text="Xato mahsulotlar:",
                font=("Arial", 10, "bold")
            ).pack(pady=5)

            frame = tk.Frame(self.window)
            frame.pack(fill="both", expand=True, padx=10)

            scrollbar = tk.Scrollbar(frame)
            scrollbar.pack(side="right", fill="y")

            listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set)
            for p in errors:
                listbox.insert("end", f"{p.name} / {p.color} — {p.error_msg}")
            listbox.pack(fill="both", expand=True)
            scrollbar.config(command=listbox.yview)

        tk.Button(
            self.window,
            text="Yopish",
            command=self.window.destroy
        ).pack(pady=10)