import json
import os
from typing import Any

import chainlit as cl
import pymupdf
from chainlit import logger
from chainlit.types import ThreadDict

from ui import _settings as settings
from ui.config.config import get_chat_settings
from ui.constants import CHAT_PROFILES, AuthSettings
from ui.external.chat_app import chat
from ui.external.db import insert_doc_into_db
from ui.schemas.assistant_response import ChatResponse

settings.setup()


# Chat profiles are used to define the chat's appearance and behavior.
@cl.set_chat_profiles
async def chat_profile() -> list[cl.ChatProfile]:
    return [
        cl.ChatProfile(
            name=CHAT_PROFILES,
            markdown_description="Chào anh/chị, em là Vivi, chuyên viên tư vấn về dịch vụ đặt vé máy bay ạ. "
            "Em có thể hỗ trợ anh/chị tìm kiếm chuyến bay, đặt vé và giải đáp các thắc mắc liên quan đến chuyến đi. "
            "Rất hân hạnh được hỗ trợ anh/chị ạ.",
            icon="/public/profile.png",
        ),
    ]


# Password authentication callback for user login.
@cl.password_auth_callback
def auth_callback(username: str, password: str) -> cl.User | None:
    # Environment variable for the password (use a secure method in production)
    valid_password = os.getenv("USER_CHAINLIT_PASSWORD", AuthSettings.DEFAULT_PASSWORD)

    if username.endswith(AuthSettings.DEFAULT_AUTH_EMAIL) and password == valid_password:
        return cl.User(identifier=username, metadata={"role": "user", "provider": "credentials"})

    return None


# Chat start event handler to initialize chat settings.
@cl.on_chat_start
async def start() -> None:
    _settings = await cl.ChatSettings(get_chat_settings()).send()

    cl.user_session.set("settings", _settings)


# Chat resume event handler to load chat history.
@cl.on_chat_resume
async def load_chat_history(thread: ThreadDict) -> None:
    # Extract primary messages from chat history
    primary_messages = [message for message in thread["steps"] if message.get("parentId") is None]

    # Store primary messages in user session under 'memory'
    cl.user_session.set("memory", primary_messages)


# Main message handler for incoming messages. and sends it to a specified API.
@cl.on_message
async def main(message: cl.Message) -> None:
    # Retrieve and update user settings
    cl_settings = cl.user_session.get("settings", {})
    cl_settings["domain"] = "cskh"

    debug_mode = cl_settings.get("debug", True)

    # Prepare metadata for request construction
    metadata: dict[str, Any] = {"debug": debug_mode, "sender_name": cl.user_session.get("user").identifier, "message_id": message.id}
    clear_history = cl_settings.get("clear_history", False)
    sender_id = message.thread_id.replace("-", "")

    # Insert file into database
    if message.elements:
        for element in message.elements:
            if element.mime == "pdf":
                try:
                    pdf_path = element.path
                    texts = [page.get_text().strip() for page in pymupdf.open(pdf_path)]
                    await insert_doc_into_db(text=texts)

                except Exception as e:
                    logger.error(f"An error occurred while processing PDF or inserting DB: {e}")

    # Construct the request payload with metadata
    if cl_settings.get("intent") and cl_settings["intent"] != "None":
        metadata["text"] = message.content
        message.content = f"/.{cl_settings['intent']}"

    params = {"content": "clear" if clear_history else message.content, "sender_id": sender_id, "metadata": metadata}
    import logging
    logging.error(f"SENDER ID: {sender_id}")
    # Get response from the bot API
    bot_response: ChatResponse = await chat(**params)

    # Handle debug information if needed
    if debug_mode:
        if steps := bot_response.metadata.get("steps"):
            for step in steps:
                await show_step(step)

    # Process and send the API response to the user
    await send_response(bot_response)


@cl.step(language="json", show_input=False)
async def show_step(data: dict[str, Any]) -> None:
    cl.context.current_step.name = "END" if data["kind"] == "end" else data["node"]["node_id"]
    cl.context.current_step.output = json.dumps(data, indent=4, ensure_ascii=False)


async def send_response(assistant_message: ChatResponse) -> None:
    try:
        # Extract the response content
        reply_message = assistant_message.content[0].text if assistant_message.content else ""

        # Send an initial placeholder message
        msg = cl.Message("")
        await msg.send()
        await cl.sleep(1)  # Pause briefly to simulate typing or processing delay

        # Update the message with the actual content
        msg.content = reply_message
        await msg.update()
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        logger.error(f"Failed to process response: {str(e)}")
        await cl.Message("An error occurred while processing the response.").send()
