from typing import Any

from comet.channel.rocketchat import RocketChatInput


class _Setting:
    channel: RocketChatInput
    url: str
    user: str
    password: str


def setup(url: str, user: str, password: str) -> None:
    _Setting.channel = RocketChatInput(
        user=user,
        password=password,
        server_url=url,
    )
    _Setting.url = url
    _Setting.user = user
    _Setting.password = password


def _create_client(url: str, user: str, password: str | None) -> RocketChatInput:
    try:
        return RocketChatInput(
            user=user,
            password=password,
            server_url=url,
        )
    except Exception as e:
        raise Exception(f"Failed to create RocketChatInput client: {e}") from e


def post_message_to_rocket_chat(message: str, room_id: str | None = None) -> Any:
    try:
        res = _Setting.channel.rocket.chat_post_message(message, room_id=room_id)
        if res.status_code != 200:
            if res.status_code == 401:
                # Reinitialize the client and retry once
                _Setting.channel = _create_client(_Setting.url, _Setting.user, _Setting.password)
                res = _Setting.channel.rocket.chat_post_message(message, room_id=room_id)
                if res.status_code != 200:
                    raise Exception(f"Failed to send ticket after reinitialization: {res}")
            else:
                raise Exception(f"Failed to send ticket: {res}")
        return res
    except Exception as e:
        raise Exception(f"Exception occurred while notifying ticket: {e}") from e
