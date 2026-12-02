from ninja import NinjaAPI
from app.api_related_files.routers.companies import router as companies_router
from app.api_related_files.routers.auth import router as auth_router
from app.api_related_files.routers.profile import router as profile_router
from app.api_related_files.routers.internships import router as internships_router
from app.api_related_files.routers.logbook import router as logbook_router
api = NinjaAPI()

# Router'lar: her konu kendi dosyasında, burada sadece bağlanıyor
api.add_router("/auth", auth_router)
api.add_router("/profile", profile_router)
api.add_router("/companies", companies_router)
api.add_router("/internships", internships_router)
api.add_router("/logbook", logbook_router)
@api.get("/hello")
def hello(request):
    return {"message": "Hello, world!"}
