# app/recognition/korean_text.py
import re


def clean_text(text: str) -> str:
    """Matndan keraksiz belgilarni tozalaydi"""
    return text.strip().replace(",", "").replace(".", "")


def is_korean(text: str) -> bool:
    """Matnda Koreyscha harf bormi?"""
    return bool(re.search(r'[\uAC00-\uD7A3]', text))


def is_number(text: str) -> bool:
    """Raqammi? (koreyscha to'liq kenglikdagi raqamlarni ham tekshiradi)"""
    cleaned = text.strip().replace(",", "")
    # Koreyscha to'liq kenglikdagi raqamlar → oddiy raqamga
    normalized = cleaned.translate(str.maketrans('０１２３４５６７８９', '0123456789'))
    return normalized.isdigit()


def normalize_number(text: str) -> int:
    """Matndan raqam oladi: "４" → 4, "1,200" → 1200"""
    cleaned = text.strip().replace(",", "")
    normalized = cleaned.translate(str.maketrans('０１２３４５６７８９', '0123456789'))
    return int(normalized) if normalized.isdigit() else 0


def is_color(text: str) -> bool:
    """
    Rang ekanligini tekshiradi.
    Ranglar: 검, 곤, 노, 민, 보, 와, 카, 크, 흰 — qisqa Koreyscha so'z
    """
    return is_korean(text) and len(text.strip()) <= 4