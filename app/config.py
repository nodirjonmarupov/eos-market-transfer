# app/config.py
import sys
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional


if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent.parent

CONFIG_FILE = BASE_DIR / "config.json"


@dataclass
class RegionConfig:
    x: int
    y: int
    width: int
    height: int


@dataclass
class AppConfig:
    reader_region: Optional[RegionConfig] = None   # O'quvchi ramkasi
    writer_region: Optional[RegionConfig] = None   # Yozuvchi ramkasi


def load_config() -> AppConfig:
    """config.json dan yuklaydi, yo'q bo'lsa bo'sh config qaytaradi"""
    if not CONFIG_FILE.exists():
        return AppConfig()

    with open(CONFIG_FILE, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    config = AppConfig()

    if data.get("reader_region"):
        config.reader_region = RegionConfig(**data["reader_region"])

    if data.get("writer_region"):
        config.writer_region = RegionConfig(**data["writer_region"])

    return config


def save_config(config: AppConfig):
    """AppConfig ni config.json ga saqlaydi"""
    data = {}

    if config.reader_region:
        data["reader_region"] = asdict(config.reader_region)

    if config.writer_region:
        data["writer_region"] = asdict(config.writer_region)

    with open(CONFIG_FILE, "w", encoding="utf-8-sig") as f:
        json.dump(data, f, indent=2)
