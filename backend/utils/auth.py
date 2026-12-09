import os
import requests
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt

# Cognito details from environment
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID")
CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")

JWKS_URL = f"https://cognito-idp.{AWS_REGION}.amazonaws.com/{USER_POOL_ID}/.well-known/jwks.json"

security = HTTPBearer()

def get_current_user(res: HTTPAuthorizationCredentials = Security(security)):
    token = res.credentials
    try:
        # Fetch JWKS
        jwks = requests.get(JWKS_URL).json()
        
        # In production, cache the JWKS!
        header = jwt.get_unverified_header(token)
        device_key = None
        for key in jwks["keys"]:
            if key["kid"] == header["kid"]:
                device_key = key
                break
        
        if not device_key:
            raise HTTPException(status_code=401, detail="Invalid token kid")

        payload = jwt.decode(
            token,
            device_key,
            algorithms=["RS256"],
            audience=CLIENT_ID,
            issuer=f"https://cognito-idp.{AWS_REGION}.amazonaws.com/{USER_POOL_ID}"
        )
        return payload
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid authentication: {str(e)}")
