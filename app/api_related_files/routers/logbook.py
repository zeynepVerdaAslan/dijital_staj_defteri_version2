import os

from django.db import transaction
from django.utils import timezone
from ninja import Router, File, Form
from ninja.errors import HttpError
from ninja.files import UploadedFile
from ninja_jwt.authentication import JWTAuth

from app.models import (
    Internship,
    InternshipLogBook,
    InternshipLogBookApproval,
    InternshipLogBookAttachment,
)
from app.api_related_files.permissions import (
    check_user_allowed_role,
    get_internship_or_404,
    get_company_user_record_of_user,
    get_instructor_record_of_user,
    check_student_owns_internship,
    check_company_user_owns_internship,
    check_instructor_is_advisor_of_internship,
)
from app.api_related_files.schemas.logbook import (
    LogbookEntryWriteIn,
    LogbookEntryOut,
    LogbookPendingEntryOut,
    LogbookDecisionIn,
    LogbookDecisionOut,
    LogbookAttachmentOut,
)

router = Router(tags=["Logbook"])

# DEĞİŞEBİLİR: Defter eklerinde izin verilen dosya türleri ve en büyük boyut.
ALLOWED_ATTACHMENT_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp", ".gif",
    ".py", ".java", ".c", ".cpp", ".cs", ".js", ".ts", ".sql", ".txt", ".md", ".json",
    ".dwg", ".dxf", ".step", ".stp", ".stl",
}
MAX_ATTACHMENT_SIZE = 5 * 1024 * 1024  # 5 MB

# NOT: Sabit adresler (/pending gibi) değişken adreslerden (/{entry_id}) ÖNCE
# tanımlanmalı. Yoksa "pending" kelimesi bir id gibi eşleşir ve 405 hatası alınır.


# ---------- Yardımcı fonksiyonlar ----------

# Defter kaydının tarih ve içerik kurallarını kontrol eder.
# Oluşturma ve düzenleme endpoint'leri aynı kuralları kullanır.
def validate_logbook_entry_data(internship, payload):
    if internship.status != Internship.Status.ACTIVE:
        raise HttpError(400, "Staj aktif değilken defter kaydı yazılamaz.")

    if payload.entry_date < internship.start_date or payload.entry_date > internship.end_date:
        raise HttpError(400, "Kayıt tarihi staj tarihleri arasında olmalı.")

    if payload.entry_date > timezone.localdate():
        raise HttpError(400, "İleri tarihli kayıt yazılamaz.")

    if not payload.content.strip():
        raise HttpError(400, "Kayıt içeriği boş olamaz.")


# Defter kaydını id ile bulur; yoksa 404 fırlatır.
# Yetki kontrolleri için kaydın stajı da aynı sorguda gelir.
def get_logbook_entry_or_404(entry_id):
    entry = (
        InternshipLogBook.objects
        .select_related("internship")
        .filter(id=entry_id)
        .first()
    )
    if entry is None:
        raise HttpError(404, "Defter kaydı bulunamadı.")
    return entry


# Kaydın onay sırasının bu kullanıcıda olup olmadığını kontrol eder.
# Şirket onayı bekleyen kayda sadece o stajın şirket yetkilisi,
# hoca onayı bekleyen kayda sadece stajın danışmanı karar verebilir.
def check_user_can_decide_on_entry(user, entry):
    if entry.status == InternshipLogBook.Status.PENDING_COMPANY_APPROVAL:
        if user.role != "company":
            raise HttpError(403, "Bu kayıt şu an şirket onayı bekliyor.")
        check_company_user_owns_internship(user, entry.internship)

    elif entry.status == InternshipLogBook.Status.PENDING_INSTRUCTOR_APPROVAL:
        if user.role != "instructor":
            raise HttpError(403, "Bu kayıt şu an öğretim üyesi onayı bekliyor.")
        check_instructor_is_advisor_of_internship(user, entry.internship)

    else:
        raise HttpError(400, "Bu kayıt şu an onay beklemiyor.")


# ---------- Defter kayıtları ----------

@router.post("/internship/{internship_id}", auth=JWTAuth(), response=LogbookEntryOut)
def create_logbook_entry(request, internship_id: int, payload: LogbookEntryWriteIn):
    user = request.auth
    check_user_allowed_role(user, ["student"])
    internship = get_internship_or_404(internship_id)
    check_student_owns_internship(user, internship)

    validate_logbook_entry_data(internship, payload)

    entry = InternshipLogBook.objects.create(
        internship=internship,
        entry_date=payload.entry_date,
        content=payload.content,
    )
    return entry


@router.get("/internship/{internship_id}", auth=JWTAuth(), response=list[LogbookEntryOut])
def list_logbook_entries_of_internship(request, internship_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student", "company", "instructor"])
    internship = get_internship_or_404(internship_id)

    entries = InternshipLogBook.objects.filter(internship=internship)

    if user.role == "student":
        check_student_owns_internship(user, internship)
    elif user.role == "company":
        check_company_user_owns_internship(user, internship)
        entries = entries.exclude(status=InternshipLogBook.Status.DRAFT)
    elif user.role == "instructor":
        check_instructor_is_advisor_of_internship(user, internship)
        entries = entries.exclude(status=InternshipLogBook.Status.DRAFT)

    return entries.order_by("-entry_date", "-created_at")


# Şirket ya da hocanın, sırası kendisinde olan bütün defter kayıtlarını listeler.
# Şirket: kendi şirketindeki stajlardan şirket onayı bekleyenler.
# Hoca: danışmanı olduğu stajlardan hoca onayı bekleyenler.
@router.get("/pending", auth=JWTAuth(), response=list[LogbookPendingEntryOut])
def list_entries_waiting_for_my_decision(request):
    user = request.auth
    check_user_allowed_role(user, ["company", "instructor"])

    entries = InternshipLogBook.objects.select_related("internship__student__user")

    if user.role == "company":
        company_user = get_company_user_record_of_user(user)
        if company_user is None:
            raise HttpError(403, "Şirket yetkilisi kaydınız bulunamadı.")
        entries = entries.filter(
            internship__company_id=company_user.company_id,
            status=InternshipLogBook.Status.PENDING_COMPANY_APPROVAL,
        )
    else:
        instructor = get_instructor_record_of_user(user)
        if instructor is None:
            raise HttpError(403, "Öğretim üyesi kaydınız bulunamadı.")
        entries = entries.filter(
            internship__advisor_id=instructor.id,
            status=InternshipLogBook.Status.PENDING_INSTRUCTOR_APPROVAL,
        )

    return entries.order_by("entry_date", "created_at")


@router.put("/{entry_id}", auth=JWTAuth(), response=LogbookEntryOut)
def update_logbook_entry(request, entry_id: int, payload: LogbookEntryWriteIn):
    user = request.auth
    check_user_allowed_role(user, ["student"])
    entry = get_logbook_entry_or_404(entry_id)
    check_student_owns_internship(user, entry.internship)

    editable_statuses = [
        InternshipLogBook.Status.DRAFT,
        InternshipLogBook.Status.RETURNED_TO_STUDENT,
    ]
    if entry.status not in editable_statuses:
        raise HttpError(400, "Bu kayıt şu an düzenlenemez.")

    validate_logbook_entry_data(entry.internship, payload)

    entry.entry_date = payload.entry_date
    entry.content = payload.content
    entry.save(update_fields=["entry_date", "content", "updated_at"])
    return entry


@router.delete("/{entry_id}", auth=JWTAuth(), response={204: None})
def delete_logbook_entry(request, entry_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student"])
    entry = get_logbook_entry_or_404(entry_id)
    check_student_owns_internship(user, entry.internship)

    deletable_statuses = [
        InternshipLogBook.Status.DRAFT,
        InternshipLogBook.Status.RETURNED_TO_STUDENT,
    ]
    if entry.status not in deletable_statuses:
        raise HttpError(400, "Bu kayıt şu an silinemez.")

    # DEĞİŞEBİLİR: Geri gönderilmiş kayıt, karar geçmişiyle birlikte tamamen silinir.
    with transaction.atomic():
        InternshipLogBookApproval.objects.filter(log_book=entry).delete()
        # Kayda bağlı ekler de silinir (CASCADE); dosyalarını app/signals.py diskten siler.
        entry.delete()

    return 204, None


@router.post("/{entry_id}/submit", auth=JWTAuth(), response=LogbookEntryOut)
def submit_logbook_entry_to_company(request, entry_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student"])
    entry = get_logbook_entry_or_404(entry_id)
    check_student_owns_internship(user, entry.internship)

    allowed_statuses = [
        InternshipLogBook.Status.DRAFT,
        InternshipLogBook.Status.RETURNED_TO_STUDENT,
    ]
    if entry.status not in allowed_statuses:
        raise HttpError(400, "Bu kayıt şu an gönderilemez.")

    # DEĞİŞEBİLİR: Staj bittikten sonra son kayıtların gönderilmesine izin verilebilir.
    if entry.internship.status != Internship.Status.ACTIVE:
        raise HttpError(400, "Staj aktif değilken kayıt gönderilemez.")

    entry.status = InternshipLogBook.Status.PENDING_COMPANY_APPROVAL
    entry.save(update_fields=["status", "updated_at"])
    return entry


# ---------- Onay ve ret ----------

@router.post("/{entry_id}/approve", auth=JWTAuth(), response=LogbookEntryOut)
def approve_logbook_entry(request, entry_id: int, payload: LogbookDecisionIn):
    user = request.auth
    check_user_allowed_role(user, ["company", "instructor"])
    entry = get_logbook_entry_or_404(entry_id)
    check_user_can_decide_on_entry(user, entry)

    if entry.status == InternshipLogBook.Status.PENDING_COMPANY_APPROVAL:
        entry.status = InternshipLogBook.Status.PENDING_INSTRUCTOR_APPROVAL
    else:
        entry.status = InternshipLogBook.Status.APPROVED

    with transaction.atomic():
        entry.save(update_fields=["status", "updated_at"])
        InternshipLogBookApproval.objects.create(
            log_book=entry,
            approver=user,
            decision=InternshipLogBookApproval.Decision.APPROVED,
            comment=payload.comment.strip(),
        )

    return entry


@router.post("/{entry_id}/reject", auth=JWTAuth(), response=LogbookEntryOut)
def reject_logbook_entry(request, entry_id: int, payload: LogbookDecisionIn):
    user = request.auth
    check_user_allowed_role(user, ["company", "instructor"])
    entry = get_logbook_entry_or_404(entry_id)
    check_user_can_decide_on_entry(user, entry)

    comment = payload.comment.strip()
    if not comment:
        raise HttpError(400, "Reddederken açıklama yazmak zorunludur.")

    entry.status = InternshipLogBook.Status.RETURNED_TO_STUDENT

    with transaction.atomic():
        entry.save(update_fields=["status", "updated_at"])
        InternshipLogBookApproval.objects.create(
            log_book=entry,
            approver=user,
            decision=InternshipLogBookApproval.Decision.REJECTED,
            comment=comment,
        )

    return entry


@router.get("/{entry_id}/decisions", auth=JWTAuth(), response=list[LogbookDecisionOut])
def list_logbook_entry_decisions(request, entry_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student", "company", "instructor"])
    entry = get_logbook_entry_or_404(entry_id)

    if user.role == "student":
        check_student_owns_internship(user, entry.internship)
    elif user.role == "company":
        check_company_user_owns_internship(user, entry.internship)
    elif user.role == "instructor":
        check_instructor_is_advisor_of_internship(user, entry.internship)

    return (
        InternshipLogBookApproval.objects
        .select_related("approver")
        .filter(log_book=entry)
        .order_by("decided_at")
    )


# ---------- Dosya ekleri ----------

@router.post("/{entry_id}/attachments", auth=JWTAuth(), response=LogbookAttachmentOut)
def upload_logbook_attachment(
    request,
    entry_id: int,
    file: UploadedFile = File(...),
    description: str = Form(""),
):
    user = request.auth
    check_user_allowed_role(user, ["student"])
    entry = get_logbook_entry_or_404(entry_id)
    check_student_owns_internship(user, entry.internship)

    editable_statuses = [
        InternshipLogBook.Status.DRAFT,
        InternshipLogBook.Status.RETURNED_TO_STUDENT,
    ]
    if entry.status not in editable_statuses:
        raise HttpError(400, "Bu kayda şu an dosya eklenemez.")

    extension = os.path.splitext(file.name)[1].lower()
    if extension not in ALLOWED_ATTACHMENT_EXTENSIONS:
        raise HttpError(400, "Bu dosya türü desteklenmiyor.")

    if file.size > MAX_ATTACHMENT_SIZE:
        raise HttpError(400, "Dosya en fazla 5 MB olabilir.")

    description = description.strip()
    if len(description) > 200:
        raise HttpError(400, "Açıklama en fazla 200 karakter olabilir.")

    attachment = InternshipLogBookAttachment.objects.create(
        logbook_entry=entry,
        file=file,
        description=description,
    )
    return attachment


@router.get("/{entry_id}/attachments", auth=JWTAuth(), response=list[LogbookAttachmentOut])
def list_logbook_entry_attachments(request, entry_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student", "company", "instructor"])
    entry = get_logbook_entry_or_404(entry_id)

    if user.role == "student":
        check_student_owns_internship(user, entry.internship)
    else:
        if user.role == "company":
            check_company_user_owns_internship(user, entry.internship)
        else:
            check_instructor_is_advisor_of_internship(user, entry.internship)

        if entry.status == InternshipLogBook.Status.DRAFT:
            raise HttpError(403, "Bu kayıt henüz gönderilmedi.")

    return (
        InternshipLogBookAttachment.objects
        .filter(logbook_entry=entry)
        .order_by("id")
    )


@router.delete("/attachments/{attachment_id}", auth=JWTAuth(), response={204: None})
def delete_logbook_attachment(request, attachment_id: int):
    user = request.auth
    check_user_allowed_role(user, ["student"])

    attachment = (
        InternshipLogBookAttachment.objects
        .select_related("logbook_entry__internship")
        .filter(id=attachment_id)
        .first()
    )
    if attachment is None:
        raise HttpError(404, "Dosya bulunamadı.")

    entry = attachment.logbook_entry
    check_student_owns_internship(user, entry.internship)

    editable_statuses = [
        InternshipLogBook.Status.DRAFT,
        InternshipLogBook.Status.RETURNED_TO_STUDENT,
    ]
    if entry.status not in editable_statuses:
        raise HttpError(400, "Bu kayıttaki dosyalar şu an silinemez.")

    # Diskteki dosyayı app/signals.py otomatik olarak siler.
    attachment.delete()

    return 204, None