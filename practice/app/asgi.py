"""Точка входа для uvicorn: `uvicorn app.asgi:app --reload`."""

from app.main import create_app

app = create_app()
