# app/automation/scrolling.py
import pyautogui
import time
from app.config import RegionConfig
from app.utils.logger import get_logger

log = get_logger("scrolling")


def scroll_down(region: RegionConfig, clicks: int = 3):
    """Ramka markazida sichqoncha scroll pastga"""
    cx = region.x + region.width // 2
    cy = region.y + region.height // 2
    pyautogui.scroll(-clicks, x=cx, y=cy)
    time.sleep(0.5)
    log.debug(f"🖱 Scroll pastga: ({cx}, {cy})")
