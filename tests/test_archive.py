"""Модульні тести для `app.archive.RecentWindow`."""

from app import archive


def test_observe_handles_rotated_empty_window_without_zero_division(monkeypatch):
    current = 100.0
    monkeypatch.setattr(archive.time, "monotonic", lambda: current)

    win = archive.RecentWindow()
    assert win.observe(10) is None
    assert win.observe(20) is None
    assert win.observe(30) == 15.0

    # Симулюємо завершення вікна (90 секунд) без очікування реального часу.
    current += archive.WINDOW_SECONDS + 1
    assert win.observe(40) is None
    assert win.observe(50) is None
    assert win.observe(60) == 45.0


def test_observe_returns_none_when_empty_on_sample_boundary(monkeypatch):
    current = 100.0
    monkeypatch.setattr(archive.time, "monotonic", lambda: current)

    win = archive.RecentWindow()
    assert win.observe(10) is None
    assert win.observe(20) is None

    current += archive.WINDOW_SECONDS + 1
    assert win.observe(30) is None
