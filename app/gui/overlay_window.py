# app/gui/overlay_window.py
import tkinter as tk
from app.config import RegionConfig


class OverlayWindow:
    def __init__(self, root):
        self.root = root
        self.reader_overlay = None
        self.writer_overlay = None

    def _create_overlay(self, region: RegionConfig, mode: str) -> tk.Toplevel:
        """Berilgan koordinatada yorqin va ichi shaffof ramka yaratadi"""
        overlay = tk.Toplevel(self.root)
        overlay.overrideredirect(True)
        overlay.attributes("-topmost", True)
        overlay.attributes("-alpha", 0.95)
        overlay.attributes("-transparentcolor", "black")
        overlay.configure(bg="black")

        overlay.geometry(
            f"{region.width}x{region.height}+{region.x}+{region.y}"
        )

        border_color = "#00E676" if mode == "reader" else "#00B0FF"
        label_text = "📖 O'quvchi" if mode == "reader" else "✏ Yozuvchi"

        canvas = tk.Canvas(
            overlay,
            width=region.width,
            height=region.height,
            bg="black",
            highlightthickness=0
        )
        canvas.pack()

        # Tashqi qora soya chizig'i (oq fonda ham, qora fonda ham tiniq ko'rinishi uchun)
        canvas.create_rectangle(
            1, 1,
            region.width - 1, region.height - 1,
            outline="#111111",
            width=6
        )

        # Asosiy yorqin rangli ramka
        canvas.create_rectangle(
            3, 3,
            region.width - 3, region.height - 3,
            outline=border_color,
            width=4
        )

        # Yuqori chap burchakda yorliq foni va matni
        canvas.create_rectangle(
            3, 3,
            115, 28,
            fill=border_color,
            outline=border_color
        )
        canvas.create_text(
            10, 15,
            text=label_text,
            fill="#111111",
            font=("Arial", 10, "bold"),
            anchor="w"
        )

        return overlay

    def show_reader(self, region: RegionConfig):
        """Yorqin yashil ramka — Oquvchi"""
        if self.reader_overlay:
            self.reader_overlay.destroy()
        self.reader_overlay = self._create_overlay(region, "reader")

    def show_writer(self, region: RegionConfig):
        """Yorqin ko'k ramka — Yozuvchi"""
        if self.writer_overlay:
            self.writer_overlay.destroy()
        self.writer_overlay = self._create_overlay(region, "writer")

    def hide_all(self):
        """Barcha ramkalarni yashiradi"""
        if self.reader_overlay:
            self.reader_overlay.destroy()
            self.reader_overlay = None
        if self.writer_overlay:
            self.writer_overlay.destroy()
            self.writer_overlay = None

    def update_reader(self, region: RegionConfig):
        self.show_reader(region)

    def update_writer(self, region: RegionConfig):
        self.show_writer(region)
