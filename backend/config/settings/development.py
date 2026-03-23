"""
Django development settings for Sport Analysis project.

Geliştirme ortamına özel ayarlar.
"""
from .base import *  # noqa: F401, F403

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Geliştirme ortamında daha detaylı loglama
LOGGING["loggers"]["apps"]["level"] = "DEBUG"  # noqa: F405
