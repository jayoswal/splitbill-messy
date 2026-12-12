from functools import wraps

from fastapi.responses import JSONResponse


class MissingGroup(LookupError):
    """The group in the URL does not exist."""


def swallow(fn):
    @wraps(fn)
    def inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except MissingGroup:
            return JSONResponse(status_code=404, content={"detail": "group not found"})
        except ValueError as error:
            return JSONResponse(status_code=400, content={"detail": f"invalid {error}"})
        except Exception:
            return JSONResponse(status_code=500, content={"detail": "something broke"})

    return inner
