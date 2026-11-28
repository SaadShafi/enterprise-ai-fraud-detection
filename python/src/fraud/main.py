"""ASGI entry point: `uvicorn fraud.main:app`."""

from fraud.adapters.api.app import create_app

app = create_app()
