"""
BusinessSys/views.py — Root handlers redirecting traffic to Next.js frontend.
"""
import os
from django.conf import settings
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect

FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")


def health_check(request):
    """Lightweight liveness and database persistence check (no secrets exposed)."""
    engine = settings.DATABASES["default"].get("ENGINE", "")
    is_sqlite = "sqlite" in engine
    db_ok = True
    try:
        connection.ensure_connection()
    except Exception:
        db_ok = False

    return JsonResponse(
        {
            "status": "ok" if db_ok else "degraded",
            "database_connected": db_ok,
            "database_engine": engine.rsplit(".", 1)[-1],
            "persistent_database": not is_sqlite,
            "is_production": getattr(settings, "IS_PRODUCTION", False),
        },
        status=200 if db_ok else 503,
    )


def frontend_redirect_or_api_info(request, *args, **kwargs):
    # If a browser requests HTML, redirect to Next.js frontend
    accept = request.headers.get("accept", "")
    if "text/html" in accept:
        # Map path to frontend
        target_path = request.path
        return redirect(f"{FRONTEND_URL}{target_path}")

    return JsonResponse(
        {
            "status": "active",
            "name": "Biashara OS REST API",
            "message": "Templates disabled. Frontend is running on Next.js.",
            "frontend_url": FRONTEND_URL,
            "api_root": "/api/",
        }
    )

