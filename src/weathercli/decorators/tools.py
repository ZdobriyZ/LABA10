"""Logging, call-counting, and retry decorators."""

import functools
from collections.abc import Callable
from typing import Any, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])


def log_calls(func: F) -> F:
    """Print a function name, its arguments, and its returned result."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"[LOG] Вызов '{func.__name__}' с аргументами {args}, {kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
        return result

    return cast(F, wrapper)


def count_calls(func: F) -> F:
    """Count how many times the decorated function has been called."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: ignore[attr-defined]
    return cast(F, wrapper)


def retry(times: int = 3) -> Callable[[F], F]:
    """Retry a function up to times times when it raises an exception."""
    if times < 1:
        raise ValueError("Количество попыток должно быть не меньше 1")

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_error: Exception | None = None

            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as error:
                    last_error = error
                    print(
                        f"[RETRY] Попытка {attempt + 1} "
                        f"не удалась: {error}"
                    )

            if last_error is not None:
                raise last_error
            raise RuntimeError("Не удалось выполнить функцию")

        return cast(F, wrapper)

    return decorator
