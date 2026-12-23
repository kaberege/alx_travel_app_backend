from django.conf import settings


def _cookie_params(*, max_age: int, path: str) -> dict:
    params = {
        "httponly": getattr(settings, "AUTH_COOKIE_HTTPONLY", True),
        "secure": getattr(settings, "AUTH_COOKIE_SECURE", True),
        "samesite": getattr(settings, "AUTH_COOKIE_SAMESITE", "None"),
        "path": path,
        "max_age": max_age,
    }
    domain = getattr(settings, "AUTH_COOKIE_DOMAIN", None)
    if domain:
        params["domain"] = domain
    return params


def set_auth_cookies(response, access_token: str, refresh_token: str) -> None:
    simple_jwt = getattr(settings, "SIMPLE_JWT", {})
    access_ttl = int(simple_jwt["ACCESS_TOKEN_LIFETIME"].total_seconds())
    refresh_ttl = int(simple_jwt["REFRESH_TOKEN_LIFETIME"].total_seconds())

    response.set_cookie(
        getattr(settings, "AUTH_ACCESS_COOKIE", "access_token"),
        access_token,
        **_cookie_params(
            max_age=access_ttl,
            path=getattr(settings, "AUTH_COOKIE_PATH", "/"),
        ),
    )
    response.set_cookie(
        getattr(settings, "AUTH_REFRESH_COOKIE", "refresh_token"),
        refresh_token,
        **_cookie_params(
            max_age=refresh_ttl,
            path=getattr(settings, "AUTH_REFRESH_COOKIE_PATH", "/api/auth/"),
        ),
    )


def clear_auth_cookies(response) -> None:
    access_key = getattr(settings, "AUTH_ACCESS_COOKIE", "access_token")
    refresh_key = getattr(settings, "AUTH_REFRESH_COOKIE", "refresh_token")
    domain = getattr(settings, "AUTH_COOKIE_DOMAIN", None)
    samesite = getattr(settings, "AUTH_COOKIE_SAMESITE", "None")

    response.delete_cookie(
        access_key,
        path=getattr(settings, "AUTH_COOKIE_PATH", "/"),
        domain=domain,
        samesite=samesite,
    )
    response.delete_cookie(
        refresh_key,
        path=getattr(settings, "AUTH_REFRESH_COOKIE_PATH", "/api/auth/"),
        domain=domain,
        samesite=samesite,
    )