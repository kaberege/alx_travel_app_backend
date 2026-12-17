from django.conf import settings


def _cookie_security_kwargs():
    """Use cross-site None+Secure in production, and Lax+non-HTTPS on local DEBUG."""
    if settings.DEBUG:
        return {"secure": False, "samesite": "Lax"}
    return {"secure": True, "samesite": "None"}


def set_auth_cookies(response, access_token: str, refresh_token: str):
    """Store access and refresh JWT strings in HttpOnly cookies."""
    simple_jwt = getattr(settings, "SIMPLE_JWT", {}) or {}
    access_td = simple_jwt.get("ACCESS_TOKEN_LIFETIME")
    refresh_td = simple_jwt.get("REFRESH_TOKEN_LIFETIME")

    access_max_age = int(access_td.total_seconds()) if access_td else 900
    refresh_max_age = int(refresh_td.total_seconds()) if refresh_td else 604800
    sec = _cookie_security_kwargs()

    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=access_max_age,
        httponly=True,
        path="/",
        **sec,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,  
        max_age=refresh_max_age,
        httponly=True,
        path="/api/auth/",
        **sec,
    )


def clear_auth_cookies(response):
    """Expire both auth cookies using matching paths."""
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/api/auth/")