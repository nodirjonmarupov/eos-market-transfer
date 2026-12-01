# app/transfer/verification.py
from app.processing.models import Product
from app.utils.logger import get_logger

log = get_logger("verification")


class VerificationResult:
    def __init__(self, success: bool, expected: Product, actual: dict | None = None, reason: str = ""):
        self.success = success
        self.expected = expected
        self.actual = actual
        self.reason = reason

    def __str__(self):
        if self.success:
            return f"✅ Tasdiqlandi: {self.expected.name} / {self.expected.color} / {self.expected.quantity}"
        return f"❌ Xato: {self.reason}"


class Verifier:
    def verify(self, product: Product) -> VerificationResult:
        """
        Ko'chirilgan qatorni B Market da tekshiradi.
        TODO: EOS bilan test qilib to'ldiriladi.
        Jarayon:
        1. B Market screenshot ol
        2. OCR bilan oxirgi qatorni o'qi
        3. product bilan solishtir
        """
        log.debug(f"🔍 Tekshirilmoqda: {product.name} / {product.color}")

        # TODO: haqiqiy verification
        # screenshot → OCR → parse → compare

        return VerificationResult(
            success=True,
            expected=product,
            reason="TODO: EOS bilan test qilib to'ldiriladi"
        )

    def verify_all(self, products: list[Product]) -> tuple[list, list]:
        """
        Barcha ko'chirilgan productlarni tekshiradi.
        Qaytaradi: (passed, failed)
        """
        passed = []
        failed = []

        for product in products:
            result = self.verify(product)
            log.info(str(result))
            if result.success:
                passed.append(result)
            else:
                failed.append(result)

        return passed, failed