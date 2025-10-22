from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DEFAULT_AUTH_EMAIL: str = "@ftech.ai"
    DEFAULT_PASSWORD: str
    # Comet app settings
    VA_API_URL: str
    VA_API_KEY: str

    # Chainlit settings
    CHAINLIT_AUTH_SECRET: str
    LITERAL_API_KEY: str
    SHOW_STEPS: bool = True

    class Config:
        extra = "ignore"


_settings = Settings(_env_file=".env")


def setup() -> None:
    __external_setup()
    __constants_setup()


def __external_setup() -> None:
    from comet.utils import print_utils

    from ui.external import chat_app

    chat_app.setup(api_host=_settings.VA_API_URL, api_key=_settings.VA_API_KEY)
    print_utils.print_style_free(f"Succesfully setup VA CSKH service with URL: {_settings.VA_API_URL}")


def __constants_setup() -> None:
    from ui import constants

    constants.setup(email_auth=_settings.DEFAULT_AUTH_EMAIL, password=_settings.DEFAULT_PASSWORD)
