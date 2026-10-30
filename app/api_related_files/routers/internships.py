from ninja import Router
from ninja.errors import HttpError
from ninja_jwt.authentication import JWTAuth

from app.models import Internship, Company
from app.api_related_files.schemas.internships import InternshipWriteIn, InternshipOut
from app.api_related_files.permissions import (
    check_user_allowed_role,
    get_student_record_of_user,
)


router = Router(tags=["Internships"])


# Bir staj kaydını InternshipOut şeklinde bir sözlüğe çevirir.
# Öğrenci ve danışman adları User tablosunda olduğu için burada tek yerde toplanır;
#staj başvuru endpointi
def build_internship_output(internship):
    student = internship.student
    advisor = internship.advisor
    return {
        "id": internship.id,
        "status": internship.status,
        "start_date": internship.start_date,
        "end_date": internship.end_date,
        "created_at": internship.created_at,
        "company": {
            "id": internship.company.id,
            "name": internship.company.name,
        },
        "student": {
            "id": student.id,
            "student_no": student.student_no,
            "first_name": student.user.first_name,
            "last_name": student.user.last_name,
        },
        "advisor": None if advisor is None else {
            "id": advisor.id,
            "first_name": advisor.user.first_name,
            "last_name": advisor.user.last_name,
        },
    }

# Öğrenci yeni bir staj başvurusunu taslak olarak oluşturur.
# Öğrenci token'dan bulunur; durum her zaman draft başlar, danışmanı admin atar.
@router.post("", auth=JWTAuth(), response={201: InternshipOut})
def create_draft_internship_application(request, data: InternshipWriteIn):
    user = request.auth
    check_user_allowed_role(user, ["student"])

    student = get_student_record_of_user(user)
    if student is None:
        raise HttpError(403, "Öğrenci kaydınız bulunamadı.")

    # DEĞİŞEBİLİR: Öğrencinin herhangi bir staj kaydı varsa (completed/cancelled dahil) yeni başvuru açılamaz.
    # iptal sonrası yeniden başvuru ileride açılacak.
    if Internship.objects.filter(student=student).exists():
        raise HttpError(400, "Zaten bir staj kaydınız var.")

    company = Company.objects.filter(id=data.company_id, isActive=True).first()
    if company is None:
        raise HttpError(404, "Şirket bulunamadı.")

    # Modeldeki CheckConstraint da bunu engeller, ama o hata 500 olarak döner;
    # burada önceden kontrol edip anlaşılır bir mesaj veriyoruz.
    if data.end_date < data.start_date:
        raise HttpError(400, "Bitiş tarihi başlangıç tarihinden önce olamaz.")

    internship = Internship.objects.create(
        student=student,
        company=company,
        start_date=data.start_date,
        end_date=data.end_date,
    )
    return 201, build_internship_output(internship)
