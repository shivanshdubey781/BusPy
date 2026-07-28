from dataclasses import dataclass


@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: str
    email: str
    roles: tuple[str, ...]


def decode_access_token(token: str) -> AuthenticatedUser | None:
    """JWT placeholder. Replace with production identity provider integration."""
    if not token:
        return None
    return AuthenticatedUser(user_id="placeholder", email="portal.user@example.com", roles=("viewer",))
