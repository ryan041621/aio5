from fastapi import APIRouter, HTTPException
from app.db import get_anon_client
from app.schemas import LoginRequest, SignupRequest, TokenResponse

# 라우터 생성
router = APIRouter(prefix="/auth", tags=["auth"])

# 라우터 엔드포인트 추가
#POST /auth/signup
@router.post('/singup', response_model=TokenResponse)
def signup(payload: SignupRequest):
    # supabase 회원가입 호출
    client = get_anon_client()
    
    try:
        # 가입요청
        result = client.auth.sign_up({'email': payload.email,'password': payload.password})
    except Exception as e:
        # 가입실패
        raise HTTPException(status_code=400, detail=str(e))

    access_token = result.session.access_token
    # 가입성공
    return TokenResponse(
        access_token=access_token,
        user_id=str(result.user.id),
        email = result.user.email
    )

#POST /auth/login
@router.post('/login', response_model=TokenResponse)
def login(payload: LoginRequest):
    # authClient 생성
    client = get_anon_client()

    # 로그인 요청
    try:
        result = client.auth.sign_in_with_password({'email': payload.email,'password': payload.password})
    # 예외 발생 > HTTPException
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

    # 로그인 성공
    return TokenResponse(
        access_token=result.session.access_token,
        user_id=str(result.user.id),
        email = result.user.email
    )
