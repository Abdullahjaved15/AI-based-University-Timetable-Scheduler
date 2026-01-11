from flask import abort
from flask_login import current_user

ADMIN_ROLE = "ADMIN"
VIEWER_ROLE = "VIEWER"


def is_admin(user) -> bool:
    return bool(user and getattr(user, "role", None) == ADMIN_ROLE)


def require_admin() -> None:
    """Abort with 403 if the current user is not an admin."""
    if not is_admin(current_user):
        abort(403)

