"""Fix Pydantic v2 compatibility for iso15118's @root_validator usage.

Must be run BEFORE importing iso15118. Patches the root_validator decorator
to automatically add skip_on_failure=True when it's missing.
"""
import pydantic.deprecated.class_validators as cv

_original_root_validator = cv.root_validator

def _patched_root_validator(*args, **kwargs):
    """Wrapper that injects skip_on_failure=True for v1-style @root_validator."""
    if not args and not kwargs:
        # Called as @root_validator with no args - add skip_on_failure
        return _original_root_validator(skip_on_failure=True)
    if args and callable(args[0]) and 'skip_on_failure' not in kwargs:
        # Called as @root_validator (bare decorator on a function)
        kwargs['skip_on_failure'] = True
    elif 'skip_on_failure' not in kwargs:
        kwargs['skip_on_failure'] = True
    return _original_root_validator(*args, **kwargs)

cv.root_validator = _patched_root_validator

print("Patched root_validator for iso15118 compatibility")
