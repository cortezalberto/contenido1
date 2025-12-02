"""Celery Infrastructure."""

from app.infrastructure.celery.app import celery_app

__all__ = ["celery_app"]