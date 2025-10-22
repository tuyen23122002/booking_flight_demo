import logging
from typing import Any

from comet.app_manager import ApplicationManager
from fastapi import APIRouter

from app import utils
from app.external import rocketchat

from ._schema import RocketChatRequest


class RocketChatChannel:
    @staticmethod
    def router_api(
        app_manager: ApplicationManager,
    ) -> APIRouter:  # pylint: disable=arguments-differ
        rocketchat_webhook = APIRouter(prefix="/api/rocketchat", tags=["Webhooks"])

        @rocketchat_webhook.post("/webhook")
        async def webhook_rocketchat(data: RocketChatRequest) -> Any:
            user_message = {
                "text": data.text,
                "sender_id": data.channel_id[:24],
                "metadata": {
                    "sender_name": data.user_name,
                    "room_id": data.channel_id,
                    "message_id": data.message_id,
                },
            }
            logging.info(f"Received message from RocketChat: {data.dict()}")

            _, assistant_message = await app_manager.parse(**user_message)
            message = utils.get_message_content(assistant_message.model_dump())

            rocketchat.post_message_to_rocket_chat(message, data.channel_id)
            return assistant_message

        return rocketchat_webhook
