"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = Path("exports")


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow(_as_row(item))
    return buffer.getvalue()


def _resolve_export_path(filename: str) -> Path:
    """Повертає безпечний шлях усередині `EXPORT_DIR` або піднімає HTTP 400."""
    if not filename or Path(filename).is_absolute():
        raise HTTPException(status_code=400, detail="Некоректне ім'я файла експорту")
    base_dir = EXPORT_DIR.resolve()
    target = (base_dir / filename).resolve()
    if not target.is_relative_to(base_dir) or target == base_dir:
        raise HTTPException(
            status_code=400,
            detail="Шлях експорту виходить за межі дозволеної теки",
        )
    return target


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і лишає копію у безпечній теці експорту."""
    target = _resolve_export_path(filename)
    content = build_csv(storage.list_all())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="")
    return Response(content=content, media_type="text/csv")
