"""Test the Maint integration."""

from __future__ import annotations

from homeassistant.components.maint.const import DOMAIN
from homeassistant.components.maint.models import MaintRuntimeData, MaintTaskStore
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from tests.common import MockConfigEntry
from tests.typing import WebSocketGenerator


async def test_setup_and_remove_config_entry(hass: HomeAssistant) -> None:
    """Test setting up and removing a config entry."""
    config_entry = MockConfigEntry(
        domain=DOMAIN, data={"name": "My maint"}, title="My maint"
    )
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    runtime_data = config_entry.runtime_data
    assert isinstance(runtime_data, MaintRuntimeData)
    assert isinstance(runtime_data.task_store, MaintTaskStore)

    assert await hass.config_entries.async_remove(config_entry.entry_id)
    await hass.async_block_till_done()


async def test_entry_visible_in_integrations_list(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Ensure the config entry shows up in the integrations list."""
    assert await async_setup_component(hass, "config", {})

    config_entry = MockConfigEntry(
        domain=DOMAIN, data={CONF_NAME: "My maint"}, title="My maint"
    )
    config_entry.add_to_hass(hass)

    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": "config_entries/get",
            "domain": DOMAIN,
            "type_filter": ["system"],
        }
    )
    msg = await client.receive_json()

    assert msg["success"] is True
    assert [entry["entry_id"] for entry in msg["result"]] == [config_entry.entry_id]
