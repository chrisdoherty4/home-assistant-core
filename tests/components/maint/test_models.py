"""Tests for Maint models."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.maint.models import STORAGE_KEY, MaintTaskStore
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util


async def test_store_persists_frequency_without_next(
    hass: HomeAssistant, hass_storage: dict[str, Any]
) -> None:
    """Ensure tasks store frequency and compute next schedule."""
    store = MaintTaskStore(hass)
    await store.async_load()

    last_completed = dt_util.utcnow().date()
    task = await store.async_create_task(
        "entry-id",
        description="Filter change",
        last_completed=last_completed,
        frequency=30,
    )

    assert task.frequency == 30
    assert task.next_scheduled == last_completed + timedelta(days=task.frequency)

    stored = hass_storage[STORAGE_KEY]["data"]["entries"]["entry-id"][0]
    assert stored["frequency"] == 30
    assert "next_scheduled" not in stored
    assert stored["description"] == "Filter change"
    assert stored["last_completed"] == last_completed.isoformat()
