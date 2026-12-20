"""Pydantic v2 compatibility shim for iso15118's Pydantic v1 models.

Must be imported BEFORE any iso15118 module. Patches @root_validator to
tolerate v1-style usage (without skip_on_failure=True) that Pydantic >=2.10
now rejects as an error.
"""
try:
    import pydantic.deprecated.class_validators as cv
    _original = cv.root_validator

    def _patched(*args, **kwargs):
        if not args and not kwargs:
            return _original(skip_on_failure=True)
        if args and callable(args[0]) and 'skip_on_failure' not in kwargs:
            kwargs['skip_on_failure'] = True
        elif 'skip_on_failure' not in kwargs:
            kwargs['skip_on_failure'] = True
        return _original(*args, **kwargs)

    cv.root_validator = _patched
except Exception:
    pass  # Pydantic v1 or old v2 — no patch needed
