from collections.abc import Generator
from typing import Any, Callable

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from core.config import config
from core.security import decode_basic_access_token
from core.security import get_current_user
from db.session import get_session
from domain.auth import CurrentUser


settings = config()
bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Generator[Session, None, None]:
    yield from get_session()


def _normalized_required_roles(admin: bool, hr: bool, manager: bool) -> set[str]:
    required_roles: set[str] = set()
    if admin:
        required_roles.add("admin")
    if hr:
        required_roles.add("hr")
    if manager:
        required_roles.add("manager")
    return required_roles


def check_role(*, admin: bool = False, hr: bool = False, manager: bool = False) -> Callable[..., Any]:
    required_roles = _normalized_required_roles(admin, hr, manager)

    if not settings.is_microsoft_auth_enabled:

        def dependency(
            credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
        ) -> CurrentUser | None:
            if credentials is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Not authenticated",
                )

            current_user = decode_basic_access_token(credentials.credentials)
            if required_roles and not current_user.roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have permission to access this resource.",
                )

            if required_roles and current_user.roles:
                current_roles = {role.lower() for role in current_user.roles}
                if current_roles.isdisjoint(required_roles):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="You do not have permission to access this resource.",
                    )

            return current_user

        return dependency

    def dependency(
        current_user: CurrentUser = Depends(get_current_user),
    ) -> CurrentUser:
        if required_roles and not current_user.roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource.",
            )

        if required_roles and current_user.roles:
            current_roles = {role.lower() for role in current_user.roles}
            if current_roles.isdisjoint(required_roles):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have permission to access this resource.",
                )

        return current_user

    return dependency


def get_request_user() -> CurrentUser:
    def dependency(
        credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
    ) -> CurrentUser:
        if not settings.is_microsoft_auth_enabled:
            if credentials is not None:
                return decode_basic_access_token(credentials.credentials)

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        if credentials is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        return get_current_user(credentials.credentials)

    return dependency
