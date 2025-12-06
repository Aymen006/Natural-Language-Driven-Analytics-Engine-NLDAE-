"""Small helper utilities used across the project."""


def ensure_list(x):
    if x is None:
        return []
    return x if isinstance(x, list) else [x]
