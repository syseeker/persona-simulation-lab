"""Verify platform OIDC tokens before deriving a private job owner.

Neither the HTTP body nor forwarded identity headers participate in ownership.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import time

import httpx
import jwt

from learning_lab.runtime_profiles import public_endpoint


@dataclass(frozen=True)
class Identity:
    owner: str


def owner_id(issuer: str, subject: str) -> str:
    if not issuer or not subject:
        raise ValueError('A verified issuer and subject are required')
    return hashlib.sha256((issuer + '\0' + subject).encode()).hexdigest()


def listed_owner(path_name: str, owner: str) -> bool:
    path = os.getenv(path_name)
    if not path:
        return False
    try:
        values = Path(path).read_text().splitlines()
    except OSError:
        return False
    return owner in {line.strip() for line in values if re.fullmatch(r'[a-f0-9]{64}', line.strip())}


class IdentityVerifier:
    def __init__(self):
        self.issuer = os.getenv('LAB_OIDC_ISSUER', '').rstrip('/')
        self.audience = os.getenv('LAB_OIDC_AUDIENCE', '')
        address = os.getenv('LAB_OIDC_JWKS_URL', '')
        try:
            self.jwks_url = public_endpoint(address) if address else ''
        except ValueError:
            self.jwks_url = ''  # Fail private reads closed; keep the public guide available.
        self.keys = None
        self.expires_at = 0.0

    @property
    def configured(self) -> bool:
        return bool(self.issuer and self.audience and self.jwks_url)

    async def _keys(self, *, refresh=False):
        if not refresh and self.keys is not None and time.monotonic() < self.expires_at:
            return self.keys
        async with httpx.AsyncClient(timeout=5, follow_redirects=False) as client:
            response = await client.get(self.jwks_url)
            response.raise_for_status()
            if len(response.content) > 65536:
                raise ValueError('Identity key set is too large')
            keys = jwt.PyJWKSet.from_dict(response.json())
        self.keys, self.expires_at = keys, time.monotonic() + 300
        return keys

    async def verify(self, authorization: str) -> Identity:
        if not self.configured:
            raise RuntimeError('Platform identity verification is not configured')
        if not authorization.startswith('Bearer ') or len(authorization) > 16384:
            raise ValueError('A platform bearer token is required')
        token = authorization[7:]
        try:
            header = jwt.get_unverified_header(token)
            if header.get('alg') not in {'RS256', 'ES256'} or not isinstance(header.get('kid'), str):
                raise ValueError('Unapproved identity signing algorithm')
            for refresh in (False, True):
                keys = await self._keys(refresh=refresh)
                match = next((key for key in keys.keys if key.key_id == header['kid']
                              and key.algorithm_name == header['alg']), None)
                if match is not None:
                    break
            else:
                raise ValueError('Identity signing key is unknown')
            claims = jwt.decode(token, match.key, algorithms=[header['alg']],
                                issuer=self.issuer, audience=self.audience,
                                options={'require': ['exp', 'iat', 'iss', 'aud', 'sub']}, leeway=30)
            subject = claims['sub']
            if not isinstance(subject, str) or not 1 <= len(subject) <= 256:
                raise ValueError('Identity subject is invalid')
            return Identity(owner_id(self.issuer, subject))
        except (jwt.PyJWTError, KeyError, TypeError, httpx.HTTPError) as exc:
            raise ValueError('The platform identity could not be verified') from exc
