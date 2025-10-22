CHAT_PROFILES = "Timi"


class AuthSettings:
    DEFAULT_AUTH_EMAIL: str
    DEFAULT_PASSWORD: str


def setup(email_auth: str, password: str) -> None:
    AuthSettings.DEFAULT_AUTH_EMAIL = email_auth
    AuthSettings.DEFAULT_PASSWORD = password
