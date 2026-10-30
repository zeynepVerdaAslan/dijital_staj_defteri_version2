from ninja import Schema


class LoginIn(Schema):
    email: str
    password: str


class RefreshTokenIn(Schema):
    refresh_token: str
