from ninja import Router
from ninja_jwt.authentication import JWTAuth
from app.models import Company
from app.api_related_files.schemas.internships import CompanySummaryOut
from app.api_related_files.permissions import check_user_allowed_role

router = Router(tags=["Companies"])


# DEĞİŞEBİLİR: Öğrenci şirketi listeden seçtiği için var.
# Öğrenci yeni şirket bilgisi yazacak şekilde değişirse bu endpoint kaldırılır.
# DEĞİŞEBİLİR: Listeyi öğrenci, öğretim üyesi ve şirket yetkilisi görebilir.
# Aktif şirketleri ada göre sıralı döndürür.
# search verilirse adında o metin geçen şirketler döner (büyük/küçük harf duyarsız).
@router.get("", auth=JWTAuth(), response=list[CompanySummaryOut])
def list_active_companies(request, search: str = ""):
    check_user_allowed_role(request.auth, ["student", "instructor", "company","admin"])

    companies = Company.objects.filter(isActive=True)
    if search:
        companies = companies.filter(name__icontains=search)
    return companies.order_by("name")