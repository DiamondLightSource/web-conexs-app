import logging
import os

import jwt
import requests
from fastapi import (
    Depends,
    HTTPException,
    status,
)
from fastapi.security.http import HTTPAuthorizationCredentials, HTTPBearer

from .authz import authz_check_opa

logger = logging.getLogger(__name__)

# False so we dont get a 403 when it should be a 401
get_bearer_token = HTTPBearer(auto_error=False)

oidc_well_known_endpoint = os.environ.get("OIDC_WELL_KNOWN_ENDPOINT")
oidc_id_key = os.environ.get("OIDC_ID_KEY", "fedid")
authz_key = os.environ.get("AUTHZ_CHECK")

AUTH_OPA = "OPA"
AUTH_NONE = "NONE"

dev = False
env_value = os.environ.get("FASTAPI_APP_ENV")


if env_value and env_value == "development":
    print("RUNNING IN DEV MODE")
    dev = True


def get_oidc_config(well_known):
    resp = requests.get(well_known)
    config = resp.json()

    client = jwt.PyJWKClient(config["jwks_uri"])
    algs = config["id_token_signing_alg_values_supported"]
    issuer = config["issuer"]

    return client, algs, issuer


if env_value and env_value == "development":
    print("RUNNING IN DEV MODE")
    dev = True
else:
    client, algs, issuer = get_oidc_config(oidc_well_known_endpoint)


async def get_current_user(
    auth: HTTPAuthorizationCredentials = Depends(get_bearer_token),
):
    if auth is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user token",
        )

    if dev:
        return auth.credentials

    try:
        signing_key = client.get_signing_key_from_jwt(auth.credentials)
        decoded_token = jwt.decode(
            auth.credentials,
            signing_key.key,
            algorithms=algs,
            verify=True,
            issuer=issuer,
            options={"verify_aud": False},
        )

        id = decoded_token[oidc_id_key]

    except Exception as e:
        logging.exception(e)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user token",
        )

    if authz_key == AUTH_OPA:
        if authz_check_opa(auth.credentials):
            return id
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access Forbidden",
            )
    elif authz_key == AUTH_NONE:
        return id
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authz not configured",
        )
