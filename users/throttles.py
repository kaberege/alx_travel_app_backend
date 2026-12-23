from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class AuthBurstThrottle(AnonRateThrottle):
    scope = "auth_burst"


class PasswordChangeThrottle(UserRateThrottle):
    scope = "password_change"