# app/recognition/ocr_reader.py
import atexit
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np
# app/recognition/ocr_reader.py boshiga
from app.utils.logger import get_logger
from app.config import RegionConfig
log = get_logger("recognition")

_ocr_process = None


def _get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        # Avval .exe turgan papka yonidagi ocr_engine ni tekshiramiz
        if (exe_dir / "ocr_engine").exists():
            return exe_dir
        # Zaxira variant: agar --add-data orqali _MEIPASS ichiga qo'shilgan bo'lsa
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass and (Path(meipass) / "ocr_engine").exists():
            return Path(meipass)
        return exe_dir
    return Path(__file__).resolve().parents[2]


def _close_ocr():
    global _ocr_process
    if _ocr_process is not None and _ocr_process.poll() is None:
        _ocr_process.terminate()
        _ocr_process = None


atexit.register(_close_ocr)


def get_ocr() -> subprocess.Popen:
    global _ocr_process
    if _ocr_process is not None and _ocr_process.poll() is None:
        return _ocr_process

    base_dir = _get_base_dir()
    engine_dir = base_dir / "ocr_engine"
    exe_path = engine_dir / "PaddleOCR-json.exe"
    config_path = engine_dir / "models" / "config_korean.txt"

    if not exe_path.exists():
        raise FileNotFoundError(f"PaddleOCR-json.exe topilmadi: {exe_path}")
    if not config_path.exists():
        raise FileNotFoundError(f"Korean config topilmadi: {config_path}")

    _ocr_process = subprocess.Popen(
        [str(exe_path), f"-config_path={config_path}"],
        cwd=str(engine_dir),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8", errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )

    while True:
        line = _ocr_process.stdout.readline()
        if not line:
            raise RuntimeError("PaddleOCR-json ishga tushmadi.")
        if "OCR init completed." in line:
            break

    return _ocr_process


def _run_ocr(image: np.ndarray) -> List[dict]:
    if image is None or image.size == 0:
        return []

    proc = get_ocr()

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        temp_path = tmp.name

    try:
        cv2.imwrite(temp_path, image)
        payload = json.dumps({"image_path": temp_path}, ensure_ascii=False) + "\n"
        proc.stdin.write(payload)
        proc.stdin.flush()

        response_line = proc.stdout.readline()
        if not response_line:
            return []

        result = json.loads(response_line)
        if result.get("code") == 100:
            return result.get("data", [])
        return []
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def read_text(image: np.ndarray) -> List[Tuple[str, float]]:
    items = _run_ocr(image)
    output = []
    for item in items:
        text = item.get("text", "")
        confidence = float(item.get("score", 0.0))
        output.append((text, confidence))
    return output


def read_text_with_coords(image: np.ndarray) -> List[dict]:
    items = _run_ocr(image)
    log.debug(f"OCR raw: {items}") 
    output = []
    for item in items:
        coords = item.get("box", [[0, 0], [0, 0], [0, 0], [0, 0]])
        text = item.get("text", "")
        confidence = float(item.get("score", 0.0))
        y_center = (coords[0][1] + coords[2][1]) / 2

        output.append({
            "text": text,
            "confidence": confidence,
            "y_center": y_center,
            "coords": coords,
        })
    return output

def read_all_rows(region: RegionConfig, max_scroll: int = 50) -> list:
    """
    Jadval oxirigacha scroll qilib barcha qatorlarni o'qiydi.
    Yangi qator kelmasa — tugadi deb hisoblaydi.
    """
    from app.recognition.screenshot import capture_window
    from app.automation.scrolling import scroll_down

    all_items = []
    last_texts = set()
    scroll_count = 0

    while scroll_count < max_scroll:
        # Screenshot ol
        image = capture_window(region.x, region.y, region.width, region.height)
        items = _run_ocr(image)

        # Yangi qatorlar bormi?
        current_texts = set(i.get("text", "") for i in items)
        new_texts = current_texts - last_texts

        if not new_texts and scroll_count > 0:
            log.info(f"✅ Jadval tugadi — {scroll_count} scroll, {len(all_items)} qator")
            break

        # Yangilarini qo'sh
        for item in items:
            if item.get("text", "") in new_texts:
                box = item.get("box", [[0,0],[0,0],[0,0],[0,0]]); item["y_center"] = (box[0][1] + box[2][1]) / 2
                item["coords"] = box
                item["text"] = item.get("text", ""); all_items.append(item)

        last_texts = current_texts
        scroll_count += 1
        scroll_down(region)

    return all_items
