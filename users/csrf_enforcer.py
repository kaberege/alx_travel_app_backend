import logging
from rest_framework import exceptions
from rest_framework.authentication import CSRFCheck

logger = logging.getLogger(__name__)

UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def enforce_csrf(request) -> None:
    """
    Validate CSRF token on unsafe requests using DRF's CSRFCheck helper,
    keeping Django's CsrfViewMiddleware untouched for Admin and session views.
    """
    if request.method not in UNSAFE_METHODS:
        return

    check = CSRFCheck(lambda _req: None)
    check.process_request(request)
    reason = check.process_view(request, None, (), {})
    if reason:
        user = getattr(request, "user", None)
        user_id = getattr(user, "pk", None)

        logger.warning(
            "CSRF check failed | reason=%s method=%s path=%s user_id=%s",
            reason,
            request.method,
            request.path,
            user_id,
        )
        raise exceptions.PermissionDenied("CSRF verification failed.")