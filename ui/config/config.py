from chainlit import input_widget

from ui._settings import _settings

INTENTS = {
    "GREETING": "GREETING",
    "OTHER": "OTHER",
    "ERR_TRANSACTION": "ERR_TRANSACTION",
    "HD_INFO": "HD_INFO",
    "REQUEST_HUMAN": "REQUEST_HUMAN",
    "CHANGE_LINKED_ACCOUNT": "CHANGE_LINKED_ACCOUNT",
    "REQUEST_RESET_PASSWORD": "REQUEST_RESET_PASSWORD",
    "NOTI_USER_PROVIDE_NOT_ENOUGH_IMAGES": "NOTI_USER_PROVIDE_NOT_ENOUGH_IMAGES",
    "NOTI_USER_PROVIDE_ENOUGH_IMAGES": "NOTI_USER_PROVIDE_ENOUGH_IMAGES",
    "None": "None",
}


def get_chat_settings() -> list[input_widget.InputWidget]:
    return [
        input_widget.Switch(
            id="debug",
            label="Display Steps",
            initial=_settings.SHOW_STEPS,
            description="Display the steps of the conversation for debugging purposes.",
            type="switch",
        ),
        input_widget.Switch(
            id="clear_history",
            label="Clear History",
            initial=False,
            description="Clear the chat history.",
            type="switch",
        ),
        input_widget.Select(
            id="intent",
            label="Trigger Intent",
            items=INTENTS,
            initial_value="None",
            description="Select the intent that will trigger the conversation.",
        ),
    ]
