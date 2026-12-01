# app/gui/controls.py
import threading
from app.transfer.transfer_engine import TransferEngine
from app.transfer.input_handler import InputHandler
from app.config import RegionConfig
from app.utils.logger import get_logger

log = get_logger("controls")


class TransferController:
    def __init__(self, window):
        self.window = window
        self.engine = TransferEngine()
        self.input_handler = InputHandler()
        self.writer_region = None
        self._thread = None

    def start(self, products: list, writer_region: RegionConfig):
        self.engine = TransferEngine()
        self.writer_region = writer_region
        self.input_handler = InputHandler(writer_region=writer_region)
        self._thread = threading.Thread(
            target=self._run,
            args=(products,),
            daemon=True
        )
        self._thread.start()
        log.info(f"▶ Transfer boshlandi: {len(products)} ta mahsulot")

    def _safe_update(self, func, *args):
        """GUI ni main threaddan xavfsiz yangilash"""
        self.window.root.after(0, func, *args)

    def _run(self, products: list):
        total = len(products)

        for i, product in enumerate(products):
            if self.engine._stopped:
                break

            self._safe_update(
                self.window.update_status,
                f"→ {product.name} / {product.color}"
            )

            success = self.engine.transfer_one(product, self.input_handler)

            if success:
                self._safe_update(self.window.update_progress, i + 1, total)
            else:
                self._safe_update(
                    self.window.update_error,
                    f"{product.name} / {product.color}"
                )

        self._safe_update(self.window.update_status, "✅ Transfer yakunlandi")
        log.info("✅ Transfer yakunlandi")

    def pause(self):
        self.engine.pause()
        self._safe_update(self.window.update_status, "⏸ To'xtatildi")

    def resume(self):
        self.engine.resume()
        self._safe_update(self.window.update_status, "▶ Davom ettirildi")

    def stop(self):
        self.engine.stop()
        self._safe_update(self.window.update_status, "⏹ Bekor qilindi")
