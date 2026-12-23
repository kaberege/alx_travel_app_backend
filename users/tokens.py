from django.db import transaction
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken


def revoke_all_user_refresh_tokens(user) -> int:
    """
    Blacklist all non-expired, not-yet-blacklisted refresh tokens for `user`.
    Intended for password change/reset, logout-all-devices, and account suspension.

    Returns the number of tokens newly blacklisted.
    """
    now = timezone.now()

    with transaction.atomic():
        token_ids = list(
            OutstandingToken.objects.filter(
                user=user,
                expires_at__gt=now,
            )
            .exclude(blacklistedtoken__isnull=False)
            .values_list("id", flat=True)
        )
        if not token_ids:
            return 0

        created = BlacklistedToken.objects.bulk_create(
            [BlacklistedToken(token_id=token_id) for token_id in token_ids],
            ignore_conflicts=True,
        )
        return len(created)

def issue_token_pair(user) -> tuple[str, str]:
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token), str(refresh)