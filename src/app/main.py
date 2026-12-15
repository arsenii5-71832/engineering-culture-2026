"""HTTP-шар сервісу зі структурованим JSON-логуванням та метриками."""

from __future__ import annotations

import json
import logging
import sys
import time
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        extra = getattr(record, "fields", None)
        if isinstance(extra, dict):
            payload.update(extra)
        return json.dumps(payload, ensure_ascii=False)


def _configure_logger() -> logging.Logger:
    configured = logging.getLogger("app")
    configured.setLevel(logging.INFO)
    if not configured.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(_JsonFormatter())
        configured.addHandler(handler)
    configured.propagate = False
    return configured


logger = _configure_logger()


def _percentile(values: list[float], share: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(share * (len(ordered) - 1))))
    return ordered[index]


class _Metrics:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: dict[str, int] = {}
        self.durations_ms: list[float] = []

    def record(self, status_code: int, duration_ms: float) -> None:
        self.requests_total += 1
        if status_code >= 500:
            self.errors_total += 1
        key = str(status_code)
        self.status_codes[key] = self.status_codes.get(key, 0) + 1
        self.durations_ms.append(duration_ms)

    def snapshot(self) -> dict[str, object]:
        return {
            "requests_total": self.requests_total,
            "errors_total": self.errors_total,
            "status_codes": dict(self.status_codes),
            "duration_ms_p95": round(_percentile(self.durations_ms, 0.95), 2),
        }


metrics = _Metrics()

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
logger.info(
    "service.start",
    extra={"fields": {"app_name": settings.app_name, "app_env": settings.app_env}},
)
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        metrics.record(500, duration_ms)
        logger.error(
            "request",
            extra={
                "fields": {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status": 500,
                    "duration_ms": duration_ms,
                    "error": type(exc).__name__,
                }
            },
        )
        raise

    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    status_code = int(response.status_code)
    metrics.record(status_code, duration_ms)

    fields = {
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
        "status": status_code,
        "duration_ms": duration_ms,
    }
    if status_code >= 500:
        logger.error("request", extra={"fields": fields})
    elif status_code >= 400:
        logger.warning("request", extra={"fields": fields})
    else:
        logger.info("request", extra={"fields": fields})

    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def get_metrics() -> dict[str, object]:
    """Поточні лічильники запитів, помилок та затримки p95 у пам'яті процесу."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    q: str | None = None,
    status: ItemStatus | None = None,
    sort: str = "created_at",
) -> list[Item]:
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    if q:
        needle = q.strip().lower()
        if needle:
            items = [item for item in items if needle in item.title.lower()]
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    logger.info("item.created", extra={"fields": {"item_id": item.id}})
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    logger.info("item.deleted", extra={"fields": {"item_id": item_id}})
