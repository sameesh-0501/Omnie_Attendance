from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache
from typing import Annotated, Any
from urllib.error import URLError
from urllib.request import urlopen

import jwt
from fastapi import HTTPException, Security, status
from fastapi.security import OAuth2AuthorizationCodeBearer
from jwt import InvalidTokenError, PyJWKClient

from core.config import config
from domain.auth import CurrentUser

settings = config()

required_scopes = [settings.azure_scope_url] if settings.azure_scope_url else []
oauth2_scopes = (
    {settings.azure_scope_url: "Access the API as the signed-in user"}
    if settings.azure_scope_url
    else {}
)

oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=(
        settings.azure_authorization_url
        or "https://login.microsoftonline.com/common/oauth2/v2.0/authorize"
    ),
    tokenUrl=(
        settings.azure_token_url
        or "https://login.microsoftonline.com/common/oauth2/v2.0/token"
    ),
    scopes=oauth2_scopes,
)


@lru_cache
def get_openid_config() -> dict[str, Any]:
    if not settings.azure_openid_config_url:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Microsoft Azure sign-in settings are not configured.",
        )

    try:
        with urlopen(settings.azure_openid_config_url, timeout=5) as response:
            return json.load(response)
    except URLError as exc:  # pragma: no cover - network dependent
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Microsoft sign-in metadata is unavailable.",
        ) from exc


@lru_cache
def get_jwk_client() -> PyJWKClient:
    return PyJWKClient(get_openid_config()["jwks_uri"])


def _scope_present(claims: dict[str, Any]) -> bool:
    token_scopes = str(claims.get("scp", "")).split()
    return settings.azure_scope in token_scopes


def create_basic_access_token(
    *,
    user_id: str,
    name: str,
    email: str,
    role: str | None = None,
    roles: list[str] | None = None,
    expires_in_seconds: int | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    lifetime = (
        expires_in_seconds
        if expires_in_seconds is not None
        else settings.basic_jwt_access_token_seconds
    )
    expires_at = now.timestamp() + lifetime

    token_roles = [role] if role else []
    if roles:
        token_roles = [str(item) for item in roles if str(item).strip()]
    if role and role not in token_roles:
        token_roles.insert(0, role)

    payload = {
        "sub": user_id,
        "name": name,
        "email": email,
        "role": token_roles[0] if token_roles else role,
        "roles": token_roles,
        "iat": int(now.timestamp()),
        "exp": int(expires_at),
    }
    return jwt.encode(payload, settings.basic_jwt_secret, algorithm="HS256")


def decode_basic_access_token(token: str) -> CurrentUser:
    try:
        claims = jwt.decode(
            token,
            settings.basic_jwt_secret,
            algorithms=["HS256"],
            options={"verify_aud": False},
        )
    except InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid basic access token.",
        ) from exc

    user_id = str(claims.get("sub") or "").strip()
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Basic access token is missing a user identifier.",
        )

    roles_claim = claims.get("roles") or claims.get("role") or []
    if isinstance(roles_claim, str):
        roles = [roles_claim]
    else:
        roles = [str(role) for role in roles_claim if str(role).strip()]

    return CurrentUser(
        id=user_id,
        name=str(claims.get("name") or user_id),
        email=str(claims.get("email")) if claims.get("email") else None,
        tenant_id=None,
        roles=roles,
    )


def get_current_user(
    token: Annotated[
        str,
        Security(oauth2_scheme, scopes=required_scopes),
    ]
) -> CurrentUser:
    if not settings.azure_issuer_url or not settings.azure_audience_url:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Microsoft Azure sign-in settings are not configured.",
        )

    try:
        signing_key = get_jwk_client().get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            signing_key,
            algorithms=["RS256"],
            audience=settings.azure_audience_url,
            issuer=settings.azure_issuer_url,
            options={"verify_signature": True},
        )
    except InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Microsoft access token.",
        ) from exc

    if not _scope_present(claims):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing required scope: {settings.azure_scope}",
        )

    user_id = str(claims.get("oid") or claims.get("sub") or "").strip()
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Microsoft access token is missing a user identifier.",
        )

    display_name = str(
        claims.get("name")
        or claims.get("preferred_username")
        or user_id
    )
    email = claims.get("preferred_username") or claims.get("upn") or claims.get("email")
    roles_claim = claims.get("roles") or claims.get("role") or []
    if isinstance(roles_claim, str):
        roles = [roles_claim]
    else:
        roles = [str(role) for role in roles_claim if str(role).strip()]

    return CurrentUser(
        id=user_id,
        name=display_name,
        email=str(email) if email else None,
        tenant_id=str(claims.get("tid")) if claims.get("tid") else None,
        roles=roles,
    )
