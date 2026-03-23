"""
Custom pagination classes.

Proje genelinde kullanılan sayfalama sınıfları.
"""
from collections import OrderedDict

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardPagination(PageNumberPagination):
    """Standart sayfalama.

    Varsayılan: 50 kayıt/sayfa, maksimum: 200.
    Query parametreleri: ?page=1&page_size=50
    """

    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 200

    def get_paginated_response(self, data: list) -> Response:
        """Tutarlı meta yapısıyla sarılmış response döner."""
        return Response(
            OrderedDict(
                [
                    ("status", "success"),
                    ("data", data),
                    (
                        "meta",
                        OrderedDict(
                            [
                                ("page", self.page.number),
                                ("page_size", self.get_page_size(self.request)),
                                ("total_count", self.page.paginator.count),
                                ("total_pages", self.page.paginator.num_pages),
                            ]
                        ),
                    ),
                ]
            )
        )

    def get_paginated_response_schema(self, schema: dict) -> dict:
        """drf-spectacular için özelleştirilmiş schema."""
        return {
            "type": "object",
            "required": ["status", "data", "meta"],
            "properties": {
                "status": {
                    "type": "string",
                    "example": "success",
                },
                "data": schema,
                "meta": {
                    "type": "object",
                    "properties": {
                        "page": {"type": "integer", "example": 1},
                        "page_size": {"type": "integer", "example": 50},
                        "total_count": {"type": "integer", "example": 100},
                        "total_pages": {"type": "integer", "example": 2},
                    },
                },
            },
        }
