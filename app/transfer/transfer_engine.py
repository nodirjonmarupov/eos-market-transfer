# app/transfer/transfer_engine.py
import time
from app.processing.models import Product, TransferSession
from app.automation.window_manager import find_eos_window, bring_to_front
from app.utils.logger import get_logger

log = get_logger("transfer")

DELAY_SHORT = 0.08
DELAY_LONG = 0.25


class TransferEngine:
    def __init__(self):
        self.session = TransferSession()
        self._paused = False
        self._stopped = False

    def pause(self):
        self._paused = True
        log.info("⏸ Transfer to'xtatildi")

    def resume(self):
        self._paused = False
        log.info("▶ Transfer davom ettirildi")

    def stop(self):
        self._stopped = True
        log.info("⏹ Transfer bekor qilindi")

    def _wait_if_paused(self):
        while self._paused and not self._stopped:
            time.sleep(0.05)

    def transfer_one(self, product: Product, input_handler) -> bool:
        try:
            self._wait_if_paused()
            if self._stopped:
                return False

            log.info(f"→ Boshlandi: {product.name} / {product.color} / {product.quantity}")

            hwnd = find_eos_window()
            if not hwnd:
                raise RuntimeError("EOS oynasi topilmadi")
            bring_to_front(hwnd)
            time.sleep(DELAY_SHORT)

            input_handler.focus_writer()

            half = product.name[:len(product.name) // 2]
            input_handler.type_text(half, hwnd=hwnd)
            time.sleep(DELAY_LONG)

            input_handler.select_color(product.color)
            time.sleep(DELAY_SHORT)

            input_handler.type_quantity(product.quantity)
            time.sleep(DELAY_SHORT)

            self.session.mark_done(product)
            log.info(f"✅ Bajarildi: {product.name} / {product.color} / {product.quantity}")
            return True

        except Exception as e:
            self.session.mark_failed(product, str(e))
            log.error(f"❌ Xato: {product.name} / {product.color} — {e}")
            return False

    def transfer_all(self, products: list[Product], input_handler):
        for product in products:
            if self._stopped:
                break
            self.session.add(product)
            self.transfer_one(product, input_handler)

        log.info(
            f"📊 Natija: {self.session.transferred} ✅ / "
            f"{self.session.failed} ❌ / "
            f"{self.session.total} jami"
        )
