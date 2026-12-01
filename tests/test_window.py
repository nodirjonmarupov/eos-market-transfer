from app.automation.window_manager import find_eos_window


def test_find_eos_window_returns_none_when_closed():
  hwnd = find_eos_window()
  assert hwnd is None, (
      f"EOS Professional yopiq bo'lishi kerak edi, lekin hwnd={hwnd} topildi!"
  )