"""
Custom JSON renderer.

Tüm başarılı API response'larını tutarlı formata sarar:
{
    "status": "success",
    "data": { ... }
}

Pagination kullanan view'larda pagination sınıfı kendi formatını uygular.
"""
from __future__ import annotations

from rest_framework.renderers import JSONRenderer


class StandardJSONRenderer(JSONRenderer):
    """Standart JSON renderer.

    Başarılı response'ları {"status": "success", "data": ...} formatına sarar.
    Pagination ve hata response'ları zaten kendi formatlarını uyguladığı için
    bunlara dokunmaz.
    """

    def render(
        self,
        data: dict | list | None,
        accepted_media_type: str | None = None,
        renderer_context: dict | None = None,
    ) -> bytes:
        """Response verisini standart formata sararak JSON'a dönüştürür."""
        # Zaten sarılmış response'lara dokunma
        # (pagination, exception handler veya view'dan gelen)
        if isinstance(data, dict) and "status" in data:
            return super().render(data, accepted_media_type, renderer_context)

        # Hata response'larına dokunma (status >= 400)
        response = renderer_context.get("response") if renderer_context else None
        if response and response.status_code >= 400:
            return super().render(data, accepted_media_type, renderer_context)

        # Başarılı response'ları standart formata sar
        wrapped = {
            "status": "success",
            "data": data,
        }

        return super().render(wrapped, accepted_media_type, renderer_context)
