from comet.exceptions import InvalidArgumentError

__all__ = ["ExternalServiceError", "InvalidArgumentError", "InvalidImageUrlError"]


class ExternalServiceError(Exception):
    pass


class InvalidImageUrlError(Exception):
    pass
