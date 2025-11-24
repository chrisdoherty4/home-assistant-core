"""Test the Maint config flow."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from homeassistant import config_entries
from homeassistant.components.maint.const import DOMAIN
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from tests.common import MockConfigEntry

pytestmark = pytest.mark.usefixtures("mock_setup_entry")


async def test_config_flow_creates_single_entry(
    hass: HomeAssistant, mock_setup_entry: AsyncMock
) -> None:
    """Test the config flow creates an entry and enforces required name."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input={CONF_NAME: "My maint"}
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "My maint"
    assert result["data"] == {CONF_NAME: "My maint"}
    assert result["options"] == {}
    assert len(mock_setup_entry.mock_calls) == 1

    config_entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert config_entry.unique_id == DOMAIN
    assert config_entry.title == "My maint"
    assert config_entry.data == {CONF_NAME: "My maint"}
    assert config_entry.options == {}


async def test_config_flow_single_instance(
    hass: HomeAssistant, mock_setup_entry: AsyncMock
) -> None:
    """Ensure only one config entry is allowed."""
    first_entry = MockConfigEntry(
        domain=DOMAIN, data={CONF_NAME: "Existing"}, title="Existing"
    )
    first_entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"
    assert len(mock_setup_entry.mock_calls) == 0


async def test_options_updates_title(hass: HomeAssistant) -> None:
    """Test renaming through options flow."""
    config_entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_NAME: "My maint"},
        title="My maint",
    )
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(config_entry.entry_id)
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={CONF_NAME: "Updated maint"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert config_entry.title == "Updated maint"
    assert config_entry.data == {CONF_NAME: "Updated maint"}
    assert config_entry.options == {CONF_NAME: "Updated maint"}
