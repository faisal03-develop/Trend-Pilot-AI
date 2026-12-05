"""Scheduling endpoints live with publishing; re-export for a stable import path."""

from app.modules.publishing.router import scheduling_router as router

__all__ = ["router"]
