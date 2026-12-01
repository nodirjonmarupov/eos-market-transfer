# app/processing/models.py
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Product:
    """Bitta mahsulot qatori — jadvaldan o'qilgan"""
    name: str                        # 품명
    color: str                       # 칼라
    quantity: int                    # 수량
    size: Optional[str] = None       # 사이즈 (V2 da)
    price: Optional[int] = None      # 거래단가 (V2 da)
    is_valid: bool = True            # validator tekshiradi
    error_msg: Optional[str] = None  # xato bo'lsa sababi


@dataclass  
class TransferSession:
    """Bitta ko'chirish sessiyasi"""
    products: list[Product] = field(default_factory=list)
    total: int = 0
    transferred: int = 0
    failed: int = 0

    def add(self, product: Product):
        self.products.append(product)
        self.total += 1

    def mark_done(self, product: Product):
        self.transferred += 1

    def mark_failed(self, product: Product, reason: str):
        product.is_valid = False
        product.error_msg = reason
        self.failed += 1

