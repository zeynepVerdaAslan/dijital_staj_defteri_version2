from ninja import Router
from ninja_jwt.authentication import JWTAuth

from app.api_related_files.schemas.profile import ProfileOut
from app.api_related_files.permissions import (
    get_student_record_of_user,
    get_instructor_record_of_user,
    get_company_user_record_of_user,
)


router = Router(tags=["Profile"])


# Profilim ekranı: giriş yapan kullanıcının bilgilerini rolüne göre döndürür.
# Üstteki alanlar herkeste aynıdır; rolüne ait blok doldurulur, diğerleri None kalır.
# Rol kaydı (Student, Instructor, CompanyUser) henüz oluşturulmamışsa blok None kalır, hata verilmez.
@router.get("/me", auth=JWTAuth(), response=ProfileOut)
def get_logged_in_user_profile_by_role(request):
    user = request.auth

    profile = {
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role,
        "student": None,
        "instructor": None,
        "company": None,
    }

    if user.role == "student":
        student = get_student_record_of_user(user)
        if student is not None:
            profile["student"] = {
                "student_no": student.student_no,
                "university": student.university.name,
                "department": student.department.name,
            }

    elif user.role == "instructor":
        instructor = get_instructor_record_of_user(user)
        if instructor is not None:
            profile["instructor"] = {
                "university": instructor.university.name,
                "department": instructor.department.name,
            }

    elif user.role == "company":
        company_user = get_company_user_record_of_user(user)
        if company_user is not None:
            profile["company"] = {
                "company_name": company_user.company.name,
                "address": company_user.company.address,
                "phone_number": company_user.company.phone_number,
            }

    return profile