from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

from .csrf_enforcer import UNSAFE_METHODS, enforce_csrf


class CookieJWTAuthentication(JWTAuthentication):
    """
    - Accepts `Authorization: Bearer <token>` for non-browser/API clients (no CSRF needed).
    - Falls back to `HttpOnly` access cookie for browsers and enforces CSRF on unsafe methods.
    """

    def authenticate(self, request):
        header = self.get_header(request)
        if header is not None:
            raw_token = self.get_raw_token(header)
        else:
            cookie_name = getattr(settings, "AUTH_ACCESS_COOKIE", "access_token")
            raw_token = request.COOKIES.get(cookie_name)
            if raw_token and request.method in UNSAFE_METHODS:
                enforce_csrf(request)

        if not raw_token:
            return None

        validated_token = self.get_validated_token(raw_token)
        user = self.get_user(validated_token)
        if not user.is_active:
            raise InvalidToken("User account is inactive.")
        return user, validated_token