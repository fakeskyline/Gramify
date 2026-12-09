"""Optional native helpers with pure-Python fallbacks."""
try:
    from ._native import camel_case as _native_camel_case
except ImportError:
    _native_camel_case = None

def camel_case(name):
    if _native_camel_case is not None:
        return _native_camel_case(name)
    head, *tail = name.split("_")
    return head + "".join(part.capitalize() for part in tail)
