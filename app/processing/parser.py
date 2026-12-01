import re
from typing import List
from app.processing.models import Product
from app.recognition.korean_text import clean_text, is_number, normalize_number

Y_THRESHOLD = 15


def _fix_ocr_name(text: str) -> str:
    t = clean_text(text)
    t = re.sub(r'(카라|나그랑)지$', r'\1T', t)
    t = re.sub(r'(라푼젤)서$', r'\1N', t)
    t = re.sub(r'(라푼젤)지$', r'\1N', t)
    return t


def _fix_ocr_color(text: str) -> str:
    t = clean_text(text)
    if t.startswith("겸"):
        return "검"
    m = re.match(r'^([가-힣])', t)
    return m.group(1) if m else t


def group_by_row(ocr_results: list) -> List[List[str]]:
    if not ocr_results:
        return []

    sorted_results = sorted(ocr_results, key=lambda x: x["y_center"])
    rows = []
    current_row = [sorted_results[0]]

    for item in sorted_results[1:]:
        last_y = current_row[-1]["y_center"]
        if abs(item["y_center"] - last_y) <= Y_THRESHOLD:
            current_row.append(item)
        else:
            row_items = sorted(current_row, key=lambda x: x["coords"][0][0])
            rows.append([clean_text(i["text"]) for i in row_items if clean_text(i["text"])])
            current_row = [item]

    row_items = sorted(current_row, key=lambda x: x["coords"][0][0])
    rows.append([clean_text(i["text"]) for i in row_items if clean_text(i["text"])])
    return rows


def parse_row(row: List[str]) -> Product | None:
    if len(row) < 3:
        return None
    if "품명" in row[0] or "칼라" in row[1]:
        return None

    name = _fix_ocr_name(row[0])
    color = _fix_ocr_color(row[1])

    numbers: List[int] = []
    for token in row[2:]:
        if is_number(token):
            val = normalize_number(token)
            if val is not None:
                numbers.append(val)

    quantity = None
    if len(numbers) >= 3:
        quantity = numbers[-2]
    elif len(numbers) >= 1:
        quantity = numbers[-1]

    if name and color and quantity is not None and quantity > 0:
        return Product(name=name, color=color, quantity=quantity)
    return None


def parse_all(ocr_results: list) -> List[Product]:
    rows = group_by_row(ocr_results)
    products = []
    for row in rows:
        product = parse_row(row)
        if product:
            products.append(product)
    return products
