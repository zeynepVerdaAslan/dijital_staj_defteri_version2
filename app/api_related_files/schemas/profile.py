from ninja import Schema


# Öğrenciye özel profil bilgileri
class StudentProfileOut(Schema):
    student_no: str
    university: str
    department: str


# Öğretim üyesine özel profil bilgileri
class InstructorProfileOut(Schema):
    university: str
    department: str


# Şirket yetkilisine özel profil bilgileri
class CompanyProfileOut(Schema):
    company_name: str
    address: str
    phone_number: str


# Profilim ekranının döneceği ana şema.
# Üstteki alanlar herkeste aynı; alttaki bloklardan sadece kullanıcının rolüne ait olan dolu gelir, diğerleri null olur.
class ProfileOut(Schema):
    user_id: int
    username: str
    email: str
    first_name: str
    last_name: str
    role: str
    student: StudentProfileOut | None = None
    instructor: InstructorProfileOut | None = None
    company: CompanyProfileOut | None = None