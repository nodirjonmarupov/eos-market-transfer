# app/gui/region_selector.py
import tkinter as tk
from app.config import RegionConfig


class RegionSelector:
    def __init__(self, parent, color: str, callback):
        self.callback = callback
        self.color = color
        self.start_x = 0
        self.start_y = 0

        # Ekran o'lchamini olish
        screen_w = parent.winfo_screenwidth()
        screen_h = parent.winfo_screenheight()

        # To'liq ekran shaffof oyna
        self.top = tk.Toplevel(parent)
        self.top.attributes("-fullscreen", True)
        self.top.attributes("-alpha", 0.3)        # shaffoflik
        self.top.attributes("-topmost", True)      # eng ustida
        self.top.configure(bg="black")
        self.top.grab_set()                        # boshqa oynalar bloklanadi

        # Canvas — ramka chizish uchun
        self.canvas = tk.Canvas(
            self.top,
            width=screen_w,
            height=screen_h,
            bg="black",
            cursor="cross",    # + kursor
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        # Yo'riqnoma matni
        self.canvas.create_text(
            screen_w // 2, 30,
            text="Ramkani torting → qo'yib yuboring",
            fill="white",
            font=("Arial", 16)
        )

        # Mouse eventlari
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Escape>", lambda e: self.top.destroy())

        self.rect = None

    def _on_press(self, event):
        """Sichqoncha bosildi — boshlang'ich nuqta"""
        self.start_x = event.x
        self.start_y = event.y

        if self.rect:
            self.canvas.delete(self.rect)

    def _on_drag(self, event):
        """Tortilmoqda — ramka ko'rsatiladi"""
        if self.rect:
            self.canvas.delete(self.rect)

        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y,
            event.x, event.y,
            outline=self.color,
            width=3
        )

    def _on_release(self, event):
        """Qo'yib yuborildi — koordinatalar saqlanadi"""
        x = min(self.start_x, event.x)
        y = min(self.start_y, event.y)
        width = abs(event.x - self.start_x)
        height = abs(event.y - self.start_y)

        if width > 10 and height > 10:  # juda kichik bo'lsa e'tiborsiz
            region = RegionConfig(x=x, y=y, width=width, height=height)
            self.top.destroy()
            self.callback(region)
        else:
            # Qaytadan urinish
            self.canvas.delete(self.rect)