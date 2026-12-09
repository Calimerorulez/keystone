from typing import Any

from keystone.config import NotifierConfig
from keystone.notifier import EventNotifier


async def test_payload_includes_camera_name_for_webhook_and_mqtt() -> None:
    notifier = EventNotifier(NotifierConfig(webhook_url="http://192.0.2.20/hook", mqtt_host="192.0.2.30"))
    sent: dict[str, Any] = {}

    async def fake_webhook(payload: dict[str, Any]) -> None:
        sent["webhook"] = payload

    async def fake_mqtt(camera_id: str, payload: dict[str, Any]) -> None:
        sent["mqtt"] = (camera_id, payload)

    notifier._send_webhook = fake_webhook  # type: ignore[method-assign]
    notifier._send_mqtt = fake_mqtt  # type: ignore[method-assign]

    await notifier.notify(
        camera_id="cam1",
        camera_name="Front Door",
        event_id="evt1",
        description="",
        tags=[],
        attributes={},
    )

    assert sent["webhook"]["cameraId"] == "cam1"
    assert sent["webhook"]["cameraName"] == "Front Door"
    assert sent["mqtt"] == ("cam1", sent["webhook"])
