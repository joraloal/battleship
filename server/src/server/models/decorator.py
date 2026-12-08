import functools
import inspect

def ensure(param: str, types, message: str | None = None):
    """Check that the argument `param` is an instance of one of the given types.

    Examples:
        @ensure("name", str)
        @ensure("course", (str, list))
        @ensure("age", int, "Age must be an integer")

    Args:
        param (str): Name of the parameter to check.
        types (type | tuple[type, ...]): Accepted type(s).
        message (str | None): Custom error message. Defaults to None.

    Raises:
        TypeError: If the decorated function has no parameter `param`, or if
            the given value does not have the expected type.
    """
    def decorator(func):
        sig = inspect.signature(func)
        if param not in sig.parameters:
            raise TypeError(f"{func.__qualname__} has no parameter '{param}'")

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            value = bound.arguments[param]
            if not isinstance(value, types):
                raise TypeError(
                    message
                    or f"{func.__qualname__}: '{param}' must be of type {types}, "
                       f"got {type(value).__name__}"
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator
