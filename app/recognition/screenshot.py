import numpy as np
from PIL import ImageGrab
from dataclasses import dataclass

@dataclass
class Region:
    x: int
    y: int
    width: int
    height: int

def capture_region(region: Region) -> np.ndarray:
    """Ekranning berilgan qismini suratga olib, numpy array qaytaradi"""
    bbox = (
        region.x,
        region.y,
        region.x + region.width,
        region.y + region.height
    )
    img = ImageGrab.grab(bbox=bbox)
    return np.array(img)

def capture_window(x: int, y: int, width: int, height: int) -> np.ndarray:
    """window_manager dan kelgan koordinatalar bilan ishlaydi"""
    region = Region(x=x, y=y, width=width, height=height)
    return capture_region(region)