import functools
from typing import Callable, Any

def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        res = func(*args, **kwargs)
        print(f"Имя: '{func.__name__}', аргументы: {args}, результат: {res}")
        return res
    return wrapper

def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            err: Exception = RuntimeError("Error")
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    err = e
            raise err
        return wrapper
    return decorator
