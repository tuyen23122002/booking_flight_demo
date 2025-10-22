import functools
import logging
import traceback
from typing import Any

from multi_agents import exceptions

_Logger = logging.getLogger(__name__)


def service_error_handler(func: Any) -> Any:
    @functools.wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception:
            traceback.print_exc()
            return _log_and_return_error(func.__name__)

    return sync_wrapper


def a_service_error_handler(func: Any) -> Any:
    @functools.wraps(func)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return await func(*args, **kwargs)
        except exceptions.InvalidImageUrlError as e:
            traceback.print_exc()
            return {"error": str(e)}
        except Exception:
            traceback.print_exc()
            return _log_and_return_error(func.__name__)

    return async_wrapper


def _log_and_return_error(func_name: str) -> dict[str, str]:
    _Logger.error(f"Error when calling service {func_name}:", exc_info=True)
    return {"result": "Error when calling service."}
