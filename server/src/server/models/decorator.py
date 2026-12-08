import functools
import inspect

def ensure(param: str, types, message: str | None = None):
    """Vérifie que l'argument `param` est d'un des types donnés.

    Exemples :
        @ensure("name", str)
        @ensure("course", (str, list))
        @ensure("age", int, "L'âge doit être un entier")
    """
    def decorator(func):
        sig = inspect.signature(func)
        if param not in sig.parameters:
            raise TypeError(f"{func.__qualname__} n'a pas de paramètre '{param}'")

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            value = bound.arguments[param]
            if not isinstance(value, types):
                raise TypeError(
                    message
                    or f"{func.__qualname__} : '{param}' doit être de type {types}, "
                       f"reçu {type(value).__name__}"
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator
