# app/gui/window.py
import tkinter as tk
from tkinter import ttk
from app.utils.logger import get_logger
from app.config import load_config, save_config
from app.gui.overlay_window import OverlayWindow

log = get_logger("gui")


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("EOS Market Transfer")
        self.root.geometry("450x400")
        self.root.resizable(False, False)

        self.config = load_config()
        self.overlay = OverlayWindow(self.root)

        self._build_ui()
        self._restore_overlays()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        tk.Label(
            self.root,
            text="EOS Market Transfer",
            font=("Arial", 14, "bold")
        ).pack(pady=10)

        region_frame = tk.Frame(self.root)
        region_frame.pack(pady=5)

        tk.Button(
            region_frame, text="🟢 O'quvchi ramkasi",
            width=18, bg="#4CAF50", fg="white",
            command=self._on_select_reader
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            region_frame, text="🔵 Yozuvchi ramkasi",
            width=18, bg="#2196F3", fg="white",
            command=self._on_select_writer
        ).grid(row=0, column=1, padx=5)

        self.reader_var = tk.StringVar(value=self._region_text("reader"))
        self.writer_var = tk.StringVar(value=self._region_text("writer"))

        tk.Label(self.root, textvariable=self.reader_var, fg="#4CAF50").pack()
        tk.Label(self.root, textvariable=self.writer_var, fg="#2196F3").pack()

        ttk.Separator(self.root).pack(fill="x", pady=8)

        self.status_var = tk.StringVar(value="Tayyor")
        tk.Label(self.root, textvariable=self.status_var, font=("Arial", 10)).pack()

        self.progress = ttk.Progressbar(self.root, length=380, mode="determinate")
        self.progress.pack(pady=8)

        self.progress_var = tk.StringVar(value="0 / 0")
        tk.Label(self.root, textvariable=self.progress_var).pack()

        self.error_var = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.error_var, fg="red").pack(pady=3)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        self.start_btn = tk.Button(btn_frame, text="▶ Start", width=10, command=self._on_start)
        self.start_btn.grid(row=0, column=0, padx=5)

        self.pause_btn = tk.Button(btn_frame, text="⏸ Pause", width=10, command=self._on_pause, state="disabled")
        self.pause_btn.grid(row=0, column=1, padx=5)

        self.stop_btn = tk.Button(btn_frame, text="⏹ Stop", width=10, command=self._on_stop, state="disabled")
        self.stop_btn.grid(row=0, column=2, padx=5)

    def _restore_overlays(self):
        if self.config.reader_region:
            self.overlay.show_reader(self.config.reader_region)
        if self.config.writer_region:
            self.overlay.show_writer(self.config.writer_region)

    def _region_text(self, which: str) -> str:
        region = self.config.reader_region if which == "reader" else self.config.writer_region
        if region:
            return f"✅ {which.capitalize()}: {region.width}x{region.height}"
        return f"❌ {which.capitalize()}: belgilanmagan"

    def _on_select_reader(self):
        from app.gui.region_selector import RegionSelector
        if self.overlay.reader_overlay:
            self.overlay.reader_overlay.destroy()
            self.overlay.reader_overlay = None
        RegionSelector(self.root, color="green", callback=self._save_reader)

    def _on_select_writer(self):
        from app.gui.region_selector import RegionSelector
        if self.overlay.writer_overlay:
            self.overlay.writer_overlay.destroy()
            self.overlay.writer_overlay = None
        RegionSelector(self.root, color="blue", callback=self._save_writer)

    def _save_reader(self, region):
        self.config.reader_region = region
        save_config(self.config)
        self.reader_var.set(f"✅ Oquvchi: {region.width}x{region.height}")
        self.overlay.show_reader(region)
        log.info(f"🟢 Oquvchi ramkasi: {region}")

    def _save_writer(self, region):
        self.config.writer_region = region
        save_config(self.config)
        self.writer_var.set(f"✅ Yozuvchi: {region.width}x{region.height}")
        self.overlay.show_writer(region)
        log.info(f"🔵 Yozuvchi ramkasi: {region}")

    def _on_start(self):
        pass

    def _on_pause(self):
        pass

    def _on_stop(self):
        pass

    def update_status(self, text: str):
        self.root.after(0, lambda: self.status_var.set(text))

    def update_progress(self, current: int, total: int):
        def _update():
            self.progress_var.set(f"{current} / {total}")
            if total > 0:
                self.progress["value"] = (current / total) * 100
        self.root.after(0, _update)

    def update_error(self, text: str):
        self.root.after(0, lambda: self.error_var.set(f"❌ {text}"))

    def _on_close(self):
        self.overlay.hide_all()
        self.root.destroy()

    def run(self):
        self.root.mainloop()
