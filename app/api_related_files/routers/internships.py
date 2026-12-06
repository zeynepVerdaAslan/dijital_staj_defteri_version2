from django.db import transaction
from ninja import Router
from ninja.errors import HttpError
from ninja_jwt.authentication import JWTAuth

from app.models import Internship, InternshipApproval, Company
from app.api_related_files.schemas.internships import (
    InternshipWriteIn,
    InternshipOut,
    InternshipDecisionIn,
    InternshipDecisionOut,
)
from app.api_related_files.permissions import (
    check_user_allowed_role,
    get_student_record_of_user,
    get_company_user_record_of_user,
    get_internship_or_404,
    check_student_owns_internship,
    check_company_user_owns_internship,
    check_instructor_is_advisor_of_internship,
)

router = Router(tags=["Internships"])


# ---------- Yardımcı fonksiyonlar ----------

# Bir staj kaydını InternshipOut şeklinde bir sözlüğe çevirir.
# Öğrenci ve danışman adları User tablosunda olduğu için burada tek yerde toplanır.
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


# Başvuruda gönderilen şirketi ve tarihleri kontrol eder, geçerliyse şirketi döndürür.
# Oluşturma ve düzenleme endpoint'leri aynı kuralları kullanır.
def validate_internship_write_data(data):
    company = Company.objects.filter(id=data.company_id, isActive=True).first()
    if company is None:
        raise HttpError(404, "Şirket bulunamadı.")

    # Modeldeki CheckConstraint da bunu engeller, ama o hata 500 olarak döner;
    # burada önceden kontrol edip anlaşılır bir mesaj veriyoruz.
    if data.end_date < data.start_date:
        raise HttpError(400, "Bitiş tarihi başlangıç tarihinden önce olamaz.")

    return company

# Başvurunun onay sırasının bu kullanıcıda olup olmadığını kontrol eder.
# Şirket onayı bekleyen başvuruya sadece o şirketin yetkilisi,
# hoca onayı bekleyen başvuruya sadece stajın danışmanı karar verebilir.
def check_user_can_decide_on_internship(user, internship):
    if internship.status == Internship.Status.PENDING_COMPANY_APPROVAL:
        if user.role != "company":
            raise HttpError(403, "Bu başvuru şu an şirket onayı bekliyor.")
        check_company_user_owns_internship(user, internship)

    elif internship.status == Internship.Status.PENDING_INSTRUCTOR_APPROVAL:
        if user.role != "instructor":
            raise HttpError(403, "Bu başvuru şu an öğretim üyesi onayı bekliyor.")
        check_instructor_is_advisor_of_internship(user, internship)

    else:
        raise HttpError(400, "Bu başvuru şu an onay beklemiyor.")


# NOT: Sabit adresler (/my, /company) değişken adreslerden (/{internship_id}) ÖNCE
# tanımlanmalı. Yoksa "company" kelimesi bir id gibi eşleşir ve 405 hatası alınır.


# ---------- Öğrenci: başvuru ----------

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

    company = validate_internship_write_data(data)

    internship = Internship.objects.create(
        student=student,
        company=company,
        start_date=data.start_date,
        end_date=data.end_date,
    )
    return 201, build_internship_output(internship)


@router.get("/my", auth=JWTAuth(), response=list[InternshipOut])
def list_logged_in_student_internships(request):
    user = request.auth
    check_user_allowed_role(user, ["student"])

    student = get_student_record_of_user(user)
    if student is None:
        raise HttpError(403, "Öğrenci kaydınız bulunamadı.")

    internships = (
        Internship.objects
        .select_related("student__user", "company", "advisor__user")
        .filter(student=student)
        .order_by("-created_at")
    )
    return [build_internship_output(internship) for internship in internships]


# ---------- Şirket: başvurular ----------

# Şirket yetkilisi kendi şirketine gelen başvuruları ve stajyerleri listeler.
# Taslaklar görünmez; ?status=... ile tek bir duruma göre süzülebilir.
@router.get("/company", auth=JWTAuth(), response=list[InternshipOut])
def list_company_internships(request, status: str | None = None):
    user = request.auth
    check_user_allowed_role(user, ["company"])

    company_user = get_company_user_record_of_user(user)
    if company_user is None:
        raise HttpError(403, "Şirket yetkilisi kaydınız bulunamadı.")

    internships = (
        Internship.objects
        .select_related("student__user", "company", "advisor__user")
        .filter(company_id=company_user.company_id)
        .exclude(status=Internship.Status.DRAFT)
    )

    if status is not None:
        if status not in Internship.Status.values:
            raise HttpError(400, "Geçersiz durum filtresi.")
        internships = internships.filter(status=status)

    return [build_internship_output(i) for i in internships.order_by("-created_at")]


# ---------- Öğrenci: tek başvuru üzerinde işlemler ----------

# Öğrenci, taslak ya da geri gönderilmiş başvurusunun şirketini ve tarihlerini düzenler.
@router.put("/{internship_id}", auth=JWTAuth(), response=InternshipOut)
def update_internship_application(request, internship_id: int, data: InternshipWriteIn):
    user = request.auth
    check_user_allowed_role(user, ["student"])

    internship = get_internship_or_404(internship_id)
    check_student_owns_internship(user, internship)

    editable_statuses = [
        Internship.Status.DRAFT,
        Internship.Status.RETURNED_TO_STUDENT,
    ]
    if internship.status not in editable_statuses:
        raise HttpError(400, "Bu başvuru şu an düzenlenemez.")

    company = validate_internship_write_data(data)

    internship.company = company
    internship.start_date = data.start_date
    internship.end_date = data.end_date
    internship.save(update_fields=["company", "start_date", "end_date"])
    return build_internship_output(internship)


@router.post("/{internship_id}/submit", auth=JWTAuth(), response=InternshipOut)
def submit_internship_application_to_company(request, internship_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student"])

    internship = get_internship_or_404(internship_id)
    check_student_owns_internship(user, internship)

    allowed_statuses = [
        Internship.Status.DRAFT,
        Internship.Status.RETURNED_TO_STUDENT,
    ]
    if internship.status not in allowed_statuses:
        raise HttpError(400, "Bu başvuru şu an gönderilemez.")

    internship.status = Internship.Status.PENDING_COMPANY_APPROVAL
    internship.save(update_fields=["status"])
    return build_internship_output(internship)

# ---------- Şirket ve hoca: başvuru onayı ----------

# Sırası gelen taraf başvuruyu onaylar.
# Şirket onaylarsa başvuru hocaya geçer; hoca onaylarsa staj başlar (active).
@router.post("/{internship_id}/approve", auth=JWTAuth(), response=InternshipOut)
def approve_internship_application(request, internship_id: int, data: InternshipDecisionIn):
    user = request.auth
    check_user_allowed_role(user, ["company", "instructor"])

    internship = get_internship_or_404(internship_id)
    check_user_can_decide_on_internship(user, internship)

    if internship.status == Internship.Status.PENDING_COMPANY_APPROVAL:
        # DEĞİŞEBİLİR: Danışman atanmadan şirket başvuruyu onaylayamaz.
        if internship.advisor_id is None:
            raise HttpError(400, "Bu başvuruya henüz danışman atanmadı. Danışman atanmadan onaylanamaz.")
        internship.status = Internship.Status.PENDING_INSTRUCTOR_APPROVAL
    else:
        internship.status = Internship.Status.ACTIVE

    with transaction.atomic():
        internship.save(update_fields=["status"])
        InternshipApproval.objects.create(
            internship=internship,
            approver=user,
            decision=InternshipApproval.Decision.APPROVED,
            comment=data.comment.strip(),
        )

    return build_internship_output(internship)


# Sırası gelen taraf başvuruyu açıklamayla reddeder; başvuru öğrenciye döner.
@router.post("/{internship_id}/reject", auth=JWTAuth(), response=InternshipOut)
def reject_internship_application(request, internship_id: int, data: InternshipDecisionIn):
    user = request.auth
    check_user_allowed_role(user, ["company", "instructor"])

    internship = get_internship_or_404(internship_id)
    check_user_can_decide_on_internship(user, internship)

    comment = data.comment.strip()
    if not comment:
        raise HttpError(400, "Reddederken açıklama yazmak zorunludur.")

    internship.status = Internship.Status.RETURNED_TO_STUDENT

    with transaction.atomic():
        internship.save(update_fields=["status"])
        InternshipApproval.objects.create(
            internship=internship,
            approver=user,
            decision=InternshipApproval.Decision.REJECTED,
            comment=comment,
        )

    return build_internship_output(internship)


# Başvuruya verilmiş bütün kararları eskiden yeniye listeler.
# Öğrenci kendi başvurusunun, şirket kendi şirketindeki başvuruların,
# hoca danışmanı olduğu başvuruların kararlarını görür.
@router.get("/{internship_id}/decisions", auth=JWTAuth(), response=list[InternshipDecisionOut])
def list_internship_decisions(request, internship_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student", "company", "instructor"])

    internship = get_internship_or_404(internship_id)

    if user.role == "student":
        check_student_owns_internship(user, internship)
    elif user.role == "company":
        check_company_user_owns_internship(user, internship)
    else:
        check_instructor_is_advisor_of_internship(user, internship)

    return (
        InternshipApproval.objects
        .select_related("approver")
        .filter(internship=internship)
        .order_by("decided_at")
    )