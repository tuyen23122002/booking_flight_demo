from typing import Any


def get_message_content(message: dict[str, Any], ignore_clear_msg: bool = False) -> str:
    if ignore_clear_msg:
        return " ".join(item["text"] for item in message["content"] if item["type"] == "text" and item["text"] != "clear_msg")

    return " ".join(item["text"] for item in message["content"] if item["type"] == "text")
