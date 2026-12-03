# app/main.py
import threading
from app.gui.window import MainWindow
from app.gui.controls import TransferController
from app.gui.status import StatusReport
from app.utils.logger import get_logger

log = get_logger("main")


def main():
    log.info("🚀 EOS Market Transfer ishga tushdi")

    window = MainWindow()
    controller = TransferController(window)

    window.start_btn.config(command=lambda: _on_start(window, controller))
    window.pause_btn.config(command=lambda: _on_pause(window, controller))
    window.stop_btn.config(command=lambda: _on_stop(window, controller))

    window.run()


def _on_start(window, controller):
    if not window.config.reader_region:
        window.update_error("Avval Oquvchi ramkasini belgilang!")
        return
    if not window.config.writer_region:
        window.update_error("Avval Yozuvchi ramkasini belgilang!")
        return

    window.start_btn.config(state="disabled")
    window.pause_btn.config(state="normal")
    window.stop_btn.config(state="normal")
    window.error_var.set("")

    thread = threading.Thread(
        target=_run_pipeline,
        args=(window, controller),
        daemon=True
    )
    thread.start()


def _run_pipeline(window, controller):
    try:
        from app.recognition.screenshot import capture_window
        from app.recognition.ocr_reader import read_text_with_coords, read_all_rows
        from app.processing.parser import parse_all
        from app.processing.validator import validate_all

        r = window.config.reader_region
        window.update_status("📸 Screenshot olinmoqda...")
        image = capture_window(r.x, r.y, r.width, r.height)

        window.update_status("🔍 OCR o'qimoqda...")
        ocr_results = read_all_rows(r)

        window.update_status("⚙ Ma'lumot tahlil qilinmoqda...")
        products = parse_all(ocr_results)
        valid, invalid = validate_all(products)

        log.info(f"📦 Topildi: {len(valid)} ta mahsulot, {len(invalid)} ta xato")

        if not valid:
            window.update_error("Mahsulot topilmadi — ramkani tekshiring!")
            window.root.after(0, lambda: _reset_controls(window))
            return

        window.update_status(f"🚀 Transfer boshlandi: {len(valid)} ta")
        controller.start(valid, window.config.writer_region)

    except Exception as e:
        log.error(f"Pipeline xato: {e}")
        window.update_error(str(e))
        window.root.after(0, lambda: _reset_controls(window))


def _reset_controls(window):
    window.start_btn.config(state="normal")
    window.pause_btn.config(state="disabled")
    window.stop_btn.config(state="disabled")


def _on_pause(window, controller):
    controller.pause()


def _on_stop(window, controller):
    controller.stop()
    _reset_controls(window)
    StatusReport(window.root, controller.engine.session)


if __name__ == "__main__":
    main()
