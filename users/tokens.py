from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

def blacklist_user_refresh_tokens(user):
    """Revoke all active refresh tokens for a user (e.g., after password change/reset)."""
    outstanding_tokens = OutstandingToken.objects.filter(
        user=user,
        expires_at__gt=timezone.now(),
    )
    for token in outstanding_tokens:
        BlacklistedToken.objects.get_or_create(token=token)