from ninja.errors import HttpError

from app.models import CompanyUser, Instructor, Internship, Student

#role izni var mı? role ün yapabilecekleri
def check_user_allowed_role(user, allowed_roles):
    if user.role not in allowed_roles:
        raise HttpError(403, "Bu işlemi yapmak için yetkiniz yok.")
#403 forbidden hatasıdır

# Kullanıcının öğrenci kaydını bulur (üniversite ve bölümle birlikte, tek sorguda).
# Kayıt yoksa None döner; hata vermez.
def get_student_record_of_user(user):
    return (
        Student.objects.select_related("university",
                                       "department")
        .filter(user=user)
        .first()
    )


# Kullanıcının öğretim üyesi kaydını bulur (üniversite ve bölümle birlikte).
# Kayıt yoksa None döner.
def get_instructor_record_of_user(user):
    return (
        Instructor.objects
        .select_related("university", "department")
        .filter(user=user)
        .first()
    )

# Kullanıcının şirket yetkilisi kaydını bulur (şirketiyle birlikte).
# Kayıt yoksa None döner.
def get_company_user_record_of_user(user):
    return (
        CompanyUser.objects
        .select_related("company")
        .filter(user=user)
        .first()
    )

# Stajı id ile bulur; yoksa 404 fırlatır.
# Cevapta gösterilecek öğrenci, şirket ve danışman bilgileri tek sorguda gelir.
def get_internship_or_404(internship_id):
    internship = (
        Internship.objects
        .select_related("student__user", "company", "advisor__user")
        .filter(id=internship_id)
        .first()
    )
    if internship is None:
        raise HttpError(404, "Staj bulunamadı.")
    return internship


# DEĞİŞEBİLİR
# Staj bu öğrenciye ait değilse 403 fırlatır.
def check_student_owns_internship(user, internship):
    student = get_student_record_of_user(user)
    if student is None or internship.student_id != student.id:
        raise HttpError(403, "Bu staj üzerinde işlem yapma yetkiniz yok.")


# Staj bu şirket yetkilisinin şirketinde değilse 403 fırlatır.
def check_company_user_owns_internship(user, internship):
    company_user = get_company_user_record_of_user(user)
    if company_user is None or internship.company_id != company_user.company_id:
        raise HttpError(403, "Bu staj üzerinde işlem yapma yetkiniz yok.")


# Bu öğretim üyesi stajın danışmanı değilse (ya da danışman atanmamışsa) 403 fırlatır.
def check_instructor_is_advisor_of_internship(user, internship):
    instructor = get_instructor_record_of_user(user)
    if instructor is None or internship.advisor_id != instructor.id:
        raise HttpError(403, "Bu staj üzerinde işlem yapma yetkiniz yok.")