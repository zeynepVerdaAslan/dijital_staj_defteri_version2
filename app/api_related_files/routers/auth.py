from ninja import Router
from ninja.errors import HttpError
from django.contrib.auth import authenticate
from ninja_jwt.tokens import RefreshToken
from ninja_jwt.authentication import JWTAuth
from ninja_jwt.exceptions import TokenError

from app.models import User
from app.api_related_files.schemas.auth import LoginIn, RefreshTokenIn


router = Router(tags=["Auth"])

# Kullanıcı giriş işlemi için bir endpoint oluşturuyoruz.
# Kullanıcıdan email ve şifre alıyoruz, ardından bu bilgileri kullanarak kullanıcıyı doğruluyoruz.
# Eğer kullanıcı bulunamazsa veya şifre yanlışsa 401 hatası döndürüyoruz.
# Başarılı giriş durumunda kullanıcı bilgilerini döndürüyoruz.
@router.post("/login")
def login(request, data: LoginIn):
    user = User.objects.filter(email__iexact=data.email).first()
    if user is None:
        raise HttpError(401, "E-posta veya şifre hatalı.")

    authenticated_user = authenticate(username=user.username, password=data.password)
    if authenticated_user is None:
        raise HttpError(401, "E-posta veya şifre hatalı.")
    refresh = RefreshToken.for_user(authenticated_user)
    return {"message": "Giriş başarılı",
            "user_id": authenticated_user.id,
            "username": authenticated_user.username,
            "email": authenticated_user.email,
            "role": authenticated_user.role,
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh)
            }


# Refresh token ile yeni bir access token almak için bir endpoint oluşturuyoruz.
# Kullanıcıdan refresh token alıyoruz, ardından bu tokeni doğruluyoruz.
# Eğer token geçersizse 401 hatası döndürüyoruz.
@router.post("/refresh")
def create_new_access_token_from_refresh_token(request, data: RefreshTokenIn):
    try:
        refresh = RefreshToken(data.refresh_token)
    except TokenError:
        raise HttpError(401, "Geçersiz veya süresi dolmuş token")
    return {"access_token": str(refresh.access_token)}


# Kullanıcı bilgisini ve rolünü yeniden öğrenmek için tek bir istek yeter.
# Her ekran için ayrıca bilgi saklamak zorunda kalmaz.
@router.get("/current-user", auth=JWTAuth())
def get_logged_in_user_info_from_access_token(request):
    user = request.auth
    return {
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role
    }