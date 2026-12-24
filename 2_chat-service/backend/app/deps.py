from dataclasses import dataclass

from fastapi import Header, HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db import get_anon_client

bearer_scheme = HTTPBearer()

@dataclass
class CurrentUser:
    id: str
    email: str
    token: str

# 공통 모듈 : 요청의 헤더 정보 중에서 인증값(토큰)을 추출해서 현재 사용자 정보 객체를 생성
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> CurrentUser:
    # if not authorization.startswith("Bearer "):
    #     raise HTTPException(status_code=401, detail="Bearer 토큰이 필요합니다")

    token = credentials.credentials
    # 토큰 부분을 잘라냄
    # token = authorization.removeprefix("Bearer ")

    client = get_anon_client()
    try:
        # auth.users table에서 토큰의 사용자 정보를 반환
        result = client.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail="유효하지 않은 토큰입니다")

    return CurrentUser(id=str(result.user.id), email=result.user.email, token=token)








