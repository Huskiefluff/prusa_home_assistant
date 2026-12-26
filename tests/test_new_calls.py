"""No call that Home Assistant has announced to remove; cameras linked to their printer."""
import asyncio
import logging

from homeassistant.helpers import device_registry as dr
from mock_prusa import UUID_MK4

DOMAIN = "prusa_connect"


async def test_no_old_calls_and_camera_link(hass, mock_prusa, cloud, caplog):
    manager = cloud.runtime_data.cameras
    for _ in range(100):
        if any(c.status for c in manager.controllers.values()):
            break
        await asyncio.sleep(0.05)
    await hass.async_block_till_done()
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), cloud.entry_id)
    printer = next(d for d in devices if (DOMAIN, UUID_MK4) in d.identifiers)
    cameras = [d for d in devices if any(i[1].startswith("camera_") for i in d.identifiers)]
    assert cameras
    assert all(d.via_device_id for d in cameras)
    assert printer.id in {d.via_device_id for d in cameras}
    assert any(d.sw_version for d in cameras)
    records = caplog.get_records("setup") + caplog.get_records("call")
    old = [r.getMessage() for r in records if "will stop working in Home Assistant" in r.getMessage()]
    assert old == []
    assert not [r for r in records if r.levelno >= logging.ERROR]
    print("\nCAMERAS LINKED:", len(cameras), "| OLD CALLS:", len(old))
