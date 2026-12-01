# app/processing/validator.py
from app.processing.models import Product
from app.recognition.korean_text import is_korean, is_color


def validate_product(product: Product) -> Product:
    """Product ni tekshiradi, is_valid va error_msg belgilaydi"""

    if not product.name or not is_korean(product.name):
        product.is_valid = False
        product.error_msg = f"Noto'g'ri nom: '{product.name}'"
        return product

    if not product.color or not is_color(product.color):
        product.is_valid = False
        product.error_msg = f"Noto'g'ri rang: '{product.color}'"
        return product

    if product.quantity <= 0:
        product.is_valid = False
        product.error_msg = f"Noto'g'ri miqdor: {product.quantity}"
        return product

    product.is_valid = True
    return product


def validate_all(products: list[Product]) -> tuple[list[Product], list[Product]]:
    """
    Barcha productlarni tekshiradi.
    Qaytaradi: (valid_list, invalid_list)
    """
    valid = []
    invalid = []

    for p in products:
        validate_product(p)
        if p.is_valid:
            valid.append(p)
        else:
            invalid.append(p)

    return valid, invalid