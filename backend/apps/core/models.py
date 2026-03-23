"""
Core abstract models.

Tüm projede kullanılan temel abstract modeller.
Her somut model bu modellerin birinden türemelidir.
"""
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Tüm modeller için temel abstract model.

    Otomatik olarak oluşturulma ve güncellenme tarihlerini takip eder.
    """

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class SoftDeleteModel(TimeStampedModel):
    """Soft delete destekli abstract model.

    Kayıtlar silinmek yerine is_deleted=True olarak işaretlenir.
    """

    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self) -> None:
        """Kaydı soft delete ile işaretler."""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])

    def restore(self) -> None:
        """Soft delete yapılmış kaydı geri yükler."""
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])
