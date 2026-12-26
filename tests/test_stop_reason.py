"""Our own check: a stuck-filament stop and its text, against the pretend Prusa server."""
from helpers import coordinator, state
from mock_prusa import UUID_MK4


async def test_stuck_filament(hass, mock_prusa, cloud):
    c = coordinator(cloud, UUID_MK4)
    assert state(hass, "sensor", UUID_MK4, "attention").state == "unknown"
    p = mock_prusa.printers[UUID_MK4]
    p["connect_state"] = p["printer_state"] = "ATTENTION"
    p["dialog_info"] = {"id": 9, "code": "04101", "title": "FILAMENT STUCK", "text": "Clear the nozzle.", "buttons": ["Resume", "Stop"]}
    await c.async_refresh()
    await hass.async_block_till_done()
    s = state(hass, "sensor", UUID_MK4, "attention")
    print("\nMESSAGE:", s.entity_id, "=", s.state, "|", s.attributes["text"], s.attributes["code"], s.attributes["buttons"])
    assert s.state == "FILAMENT STUCK" and s.attributes["text"] == "Clear the nozzle."
    p["dialog_info"] = {"id": 10, "text": "Only text"}
    await c.async_refresh()
    await hass.async_block_till_done()
    assert state(hass, "sensor", UUID_MK4, "attention").state == "Only text"
    p["dialog_info"] = None
    await c.async_refresh()
    await hass.async_block_till_done()
    assert state(hass, "sensor", UUID_MK4, "attention").state == "unknown"
    print("COMMANDS SENT BY ITSELF:", mock_prusa.commands)
    assert mock_prusa.commands == []
    assert "password" not in cloud.data
    assert await hass.config_entries.async_unload(cloud.entry_id)
