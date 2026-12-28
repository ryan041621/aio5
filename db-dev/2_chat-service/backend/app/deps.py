import hashlib
import json
from dataclasses import dataclass

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db import get_anon_client
from app.redis_client import r

# HTTPBearer 를 써야 Swagger 의 Authorize 버튼이 생긴다.
bearer_scheme = HTTPBearer()

SESSION_CACHE_TTL_SECONDS = 300


@dataclass
class CurrentUser:
    id: str
    email: str
    token: str

## 공통 모듈 : 요청 헤더 중 인증값(토큰) 추출 후 현재 사용자 정보 객체 생성
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> CurrentUser:
    token = credentials.credentials
    cache_key = f"session:{hashlib.sha256(token.encode()).hexdigest()}"
    cached = r.get(cache_key) # 레디스에서 키로 검색

    if cached:
        data = json.loads(cached)
        return CurrentUser(id=data["id"], email=data["email"], token=token)

    # 있으면 토큰 꺼내서 수파베이스 확인
    client = get_anon_client()
    try:
        #auth.users table 에서 토큰의 사용자 반환
        result = client.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail="유효하지 않은 토큰입니다")

    current_user = CurrentUser(id=str(result.user.id), email=result.user.email, token=token)
    r.set(
        cache_key,
        json.dumps({"id": current_user.id, "email": current_user.email}),
        ex=SESSION_CACHE_TTL_SECONDS,
    )
    return current_user