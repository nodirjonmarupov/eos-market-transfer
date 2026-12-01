import cv2
import numpy as np
from dataclasses import dataclass
from typing import Optional

@dataclass
class TableRegion:
    x: int
    y: int
    width: int
    height: int

def find_table(image: np.ndarray) -> Optional[TableRegion]:
    """
    Rasmdan jadval chegarasini topadi.
    Topilsa TableRegion, topilmasa None qaytaradi.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, threshold1=50, threshold2=150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    best = None
    best_area = 0

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = w * h
        # Jadval: katta to'rtburchak, kenglikdan balandroq
        if area > best_area and w > 300 and h > 200:
            best_area = area
            best = TableRegion(x=x, y=y, width=w, height=h)

    return best


def crop_table(image: np.ndarray, region: TableRegion) -> np.ndarray:
    """Jadval qismini rasmdan kesib oladi"""
    return image[
        region.y : region.y + region.height,
        region.x : region.x + region.width
    ]