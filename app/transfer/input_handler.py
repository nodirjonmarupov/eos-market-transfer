import pyautogui
import time
import ctypes
from ctypes import wintypes
from app.config import RegionConfig
from app.utils.logger import get_logger

log = get_logger("input")

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.02
ALLOWED_KEYS = {'enter', 'down', 'up', 'tab'}


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
    ]


class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT)]
    _anonymous_ = ("_input",)
    _fields_ = [("type", wintypes.DWORD), ("_input", _INPUT)]


KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP = 0x0002
INPUT_KEYBOARD = 1


def _send_unicode(char: str):
    code = ord(char)
    inp_down = INPUT(type=INPUT_KEYBOARD)
    inp_down.ki.wVk = 0
    inp_down.ki.wScan = code
    inp_down.ki.dwFlags = KEYEVENTF_UNICODE

    inp_up = INPUT(type=INPUT_KEYBOARD)
    inp_up.ki.wVk = 0
    inp_up.ki.wScan = code
    inp_up.ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP

    ctypes.windll.user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
    time.sleep(0.01)
    ctypes.windll.user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
    time.sleep(0.01)


def _send_text_sendinput(text: str):
    for char in text:
        _send_unicode(char)


def _send_text_pywinauto(hwnd: int, text: str) -> bool:
    try:
        from pywinauto import Application
        app = Application(backend="uia").connect(handle=hwnd)
        app.top_window().type_keys(text, with_spaces=True)
        return True
    except Exception as e:
        log.warning(f"pywinauto ishlamadi: {e} -> SendInput ga o'tamiz")
        return False


class InputHandler:
    def __init__(self, writer_region: RegionConfig = None, type_interval: float = 0.02):
        self.writer_region = writer_region
        self.type_interval = type_interval
        self._use_sendinput = False

    def focus_writer(self):
        if not self.writer_region:
            log.warning("Yozuvchi ramkasi belgilanmagan")
            return
        cx = self.writer_region.x + int(self.writer_region.width * 0.15)
        cy = self.writer_region.y + int(self.writer_region.height * 0.25)
        pyautogui.click(cx, cy)
        time.sleep(0.05)
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.02)
        pyautogui.press('backspace')
        time.sleep(0.04)
        log.debug(f"Focus (품명): ({cx}, {cy})")

    def type_text(self, text: str, hwnd: int = None):
        log.debug(f"Yoziladigan matn: {text}")
        if not self._use_sendinput and hwnd:
            success = _send_text_pywinauto(hwnd, text)
            if not success:
                self._use_sendinput = True
                _send_text_sendinput(text)
        else:
            _send_text_sendinput(text)

        time.sleep(0.1)
        pyautogui.press('enter')
        time.sleep(0.25)

    def select_color(self, color: str):
        log.debug(f"Rang tanlanmoqda: {color}")
        if not self.writer_region:
            pyautogui.press('enter')
            return

        try:
            from app.recognition.screenshot import capture_window
            from app.recognition.ocr_reader import read_text_with_coords
            from app.recognition.korean_text import clean_text, is_color

            image = capture_window(
                self.writer_region.x,
                self.writer_region.y,
                self.writer_region.width,
                self.writer_region.height
            )
            ocr_results = read_text_with_coords(image)

            sorted_items = sorted(ocr_results, key=lambda x: x["y_center"])
            color_items = []
            for item in sorted_items:
                cleaned = clean_text(item["text"])
                if cleaned and is_color(cleaned):
                    color_items.append((cleaned, item["y_center"]))

            log.debug(f"Dropdown ranglar: {[c for c, _ in color_items]}")

            if not color_items:
                log.warning(f"Dropdown ranglar ro'yxati bo'sh (qidirilgan: {color})")
                pyautogui.press('enter')
                time.sleep(0.1)
                return

            target_idx = next((idx for idx, (c, _) in enumerate(color_items) if c == color), None)

            if target_idx is not None:
                for _ in range(target_idx):
                    pyautogui.press('down')
                    time.sleep(0.05)
                pyautogui.press('enter')
                log.debug(f"{target_idx} ta 'down' dan keyin tanlandi: {color}")
            else:
                log.warning(f"Rang topilmadi: {color}")
                pyautogui.press('enter')

        except Exception as e:
            log.warning(f"OCR ishlamadi: {e}")
            pyautogui.press('enter')

        time.sleep(0.1)

    def type_quantity(self, quantity: int):
        pyautogui.write(str(quantity), interval=self.type_interval)
        log.debug(f"Miqdor: {quantity}")
        time.sleep(0.08)
        pyautogui.press('enter')
        log.debug("Enter - keyingi qator")

    def press_key(self, key: str):
        if key not in ALLOWED_KEYS:
            return
        pyautogui.press(key)

    def click(self, x: int, y: int):
        pyautogui.click(x, y)
