"""
Custom exception handling.

DRF exception handler'ını özelleştirerek tutarlı hata response formatı sağlar.
"""
from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


# ---------------------------------------------------------------------------
# Uygulama hata sınıfları
# ---------------------------------------------------------------------------


class ApplicationError(Exception):
    """Uygulama seviyesi hata base class'ı."""

    def __init__(
        self,
        message: str = "Bir hata oluştu.",
        code: str = "APPLICATION_ERROR",
        status_code: int = status.HTTP_400_BAD_REQUEST,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class NotFoundError(ApplicationError):
    """Kayıt bulunamadı hatası."""

    def __init__(self, message: str = "Kayıt bulunamadı.") -> None:
        super().__init__(
            message=message,
            code="NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class ValidationError(ApplicationError):
    """Validasyon hatası."""

    def __init__(self, message: str = "Geçersiz veri.") -> None:
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


class PermissionDeniedError(ApplicationError):
    """Yetki hatası."""

    def __init__(self, message: str = "Bu işlem için yetkiniz yok.") -> None:
        super().__init__(
            message=message,
            code="PERMISSION_DENIED",
            status_code=status.HTTP_403_FORBIDDEN,
        )


# ---------------------------------------------------------------------------
# DRF custom exception handler
# ---------------------------------------------------------------------------


def custom_exception_handler(exc: Exception, context: dict) -> Response | None:
    """DRF exception handler özelleştirmesi.

    Tüm hata response'larını tutarlı formata dönüştürür:
    {
        "status": "error",
        "message": "...",
        "code": "...",
        "errors": { ... }   # opsiyonel, field-level hatalar
    }
    """
    # Önce ApplicationError'ları yakala
    if isinstance(exc, ApplicationError):
        return Response(
            {
                "status": "error",
                "message": exc.message,
                "code": exc.code,
            },
            status=exc.status_code,
        )

    # DRF'in kendi handler'ını çağır (404, 403, validation vb.)
    response = exception_handler(exc, context)

    if response is not None:
        # DRF hata response'ını tutarlı formata dönüştür
        errors = None
        if isinstance(response.data, dict):
            # Field-level validation hataları
            detail = response.data.pop("detail", None)
            if response.data:
                errors = response.data
            message = str(detail) if detail else _get_default_message(response.status_code)
        elif isinstance(response.data, list):
            message = " ".join(str(item) for item in response.data)
        else:
            message = str(response.data)

        error_data: dict = {
            "status": "error",
            "message": message,
            "code": _get_error_code(response.status_code),
        }
        if errors:
            error_data["errors"] = errors

        response.data = error_data

    return response


def _get_error_code(status_code: int) -> str:
    """HTTP status kodundan hata kodu üretir."""
    mapping = {
        400: "VALIDATION_ERROR",
        401: "AUTHENTICATION_ERROR",
        403: "PERMISSION_DENIED",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        429: "THROTTLED",
        500: "INTERNAL_ERROR",
    }
    return mapping.get(status_code, "UNKNOWN_ERROR")


def _get_default_message(status_code: int) -> str:
    """HTTP status kodundan varsayılan mesaj üretir."""
    mapping = {
        400: "Geçersiz istek.",
        401: "Kimlik doğrulama gerekli.",
        403: "Bu işlem için yetkiniz yok.",
        404: "Kayıt bulunamadı.",
        405: "Bu HTTP metodu desteklenmiyor.",
        429: "Çok fazla istek. Lütfen daha sonra tekrar deneyin.",
        500: "Sunucu hatası.",
    }
    return mapping.get(status_code, "Bir hata oluştu.")
