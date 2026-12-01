import win32gui
import win32con


def find_eos_window(title_keyword="EOS Professional"):
    """EOS oynasini topib hwnd qaytaradi, topilmasa None"""
    found = []

    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title_keyword in title:
                found.append(hwnd)

    win32gui.EnumWindows(callback, None)
    return found[0] if found else None


def bring_to_front(hwnd):
    """Oynani kattalashtirmasdan/kichraytirmasdan faqat oldinga chiqaradi"""
    if win32gui.IsIconic(hwnd):
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    win32gui.SetForegroundWindow(hwnd)


def get_window_rect(hwnd):
    """Oyna koordinatalarini qaytaradi: (x, y, width, height)"""
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    return left, top, right - left, bottom - top
