from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from app.models import (
    Company,
    CompanyUser,
    Department,
    Instructor,
    Internship,
    InternshipLogBook,
    InternshipLogBookApproval,
    Student,
    University,
    User,
)

# Tüm demo hesaplarının şifresi
DEMO_PASSWORD = "Test1234!"


class Command(BaseCommand):
    help = (
        "Test için demo verisi oluşturur (üniversite, şirketler, kullanıcılar, staj, defter kayıtları). "
        "Tekrar çalıştırılınca kopya oluşturmaz."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()

        # ---------- Üniversite ve bölüm ----------
        university, _ = University.objects.get_or_create(name="Erzurum Teknik Üniversitesi")
        department, _ = Department.objects.get_or_create(
            university=university, name="Bilgisayar Mühendisliği"
        )

        # ---------- Şirketler ----------
        company_a, _ = Company.objects.get_or_create(
            name="Örnek Yazılım A.Ş.",
            defaults={
                "address": "Yakutiye, Erzurum",
                "phone_number": "0442 000 00 01",
                "isActive": True,
            },
        )
        Company.objects.get_or_create(
            name="Demo Teknoloji Ltd.",
            defaults={
                "address": "Palandöken, Erzurum",
                "phone_number": "0442 000 00 02",
                "isActive": True,
            },
        )

        # ---------- Kullanıcılar ----------
        student1_user = self.get_or_create_user(
            "ogrenci1@etu.local", "ogrenci1", User.Role.STUDENT, "Ayşe", "Yılmaz"
        )
        student2_user = self.get_or_create_user(
            "ogrenci2@etu.local", "ogrenci2", User.Role.STUDENT, "Mehmet", "Kaya"
        )
        company_user = self.get_or_create_user(
            "sirket1@etu.local", "sirket1", User.Role.COMPANY, "Ali", "Demir"
        )
        instructor_user = self.get_or_create_user(
            "ogretmen@etu.local", "ogretmen", User.Role.INSTRUCTOR, "Fatma", "Şahin"
        )

        student1, _ = Student.objects.get_or_create(
            user=student1_user,
            defaults={"university": university, "department": department, "student_no": "2021000001"},
        )
        Student.objects.get_or_create(
            user=student2_user,
            defaults={"university": university, "department": department, "student_no": "2021000002"},
        )
        company_supervisor, _ = CompanyUser.objects.get_or_create(
            user=company_user, defaults={"company": company_a}
        )
        instructor, _ = Instructor.objects.get_or_create(
            user=instructor_user, defaults={"university": university, "department": department}
        )

        # ---------- ogrenci1'in aktif stajı ----------
        internship, _ = Internship.objects.get_or_create(
            student=student1,
            defaults={
                "company": company_a,
                "advisor": instructor,
                "company_supervisor": company_supervisor,
                "start_date": today - timedelta(days=10),
                "end_date": today + timedelta(days=50),
                "status": Internship.Status.ACTIVE,
            },
        )

        # ---------- Defter kayıtları (geçmiş tarihli) ----------
        # Tarihler stajın başlangıcına göre verilir; komut sonraki günlerde tekrar
        # çalıştırılsa da aynı kayıtlar bulunur, kopya oluşmaz.
        start = internship.start_date
        Status = InternshipLogBook.Status

        self.get_or_create_entry(
            internship, start + timedelta(days=1), Status.APPROVED,
            "Şirkete oryantasyon yapıldı. Ekip tanıtıldı, geliştirme ortamı (Python, Django, "
            "PostgreSQL, Docker) kuruldu ve projenin mimarisi incelendi.",
        )
        returned_entry = self.get_or_create_entry(
            internship, start + timedelta(days=2), Status.RETURNED_TO_STUDENT,
            "Proje üzerinde çalıştım.",
        )
        self.get_or_create_entry(
            internship, start + timedelta(days=3), Status.PENDING_COMPANY_APPROVAL,
            "Kullanıcı girişi için REST API uç noktaları yazıldı ve birim testleri eklendi. "
            "Kod incelemesinde gelen geri bildirimlere göre düzenlemeler yapıldı.",
        )
        self.get_or_create_entry(
            internship, start + timedelta(days=4), Status.DRAFT,
            "React ile giriş ekranının arayüzü hazırlandı. Form doğrulama kısmı henüz bitmedi.",
        )

        approved_entry = InternshipLogBook.objects.get(
            internship=internship, entry_date=start + timedelta(days=1)
        )

        # ---------- Kararlar ----------
        Decision = InternshipLogBookApproval.Decision
        self.get_or_create_decision(
            returned_entry, company_user, Decision.REJECTED,
            "Kayıt çok kısa. Gün içinde hangi görevleri yaptığınızı, kullandığınız "
            "teknolojileri ve karşılaştığınız sorunları ayrıntılı yazınız.",
        )
        self.get_or_create_decision(
            approved_entry, company_user, Decision.APPROVED,
            "Oryantasyon gününe katıldı, bilgiler doğrudur.",
        )
        self.get_or_create_decision(
            approved_entry, instructor_user, Decision.APPROVED,
            "Uygundur.",
        )

        # ---------- admin kullanıcısı ----------
        admin_updated = User.objects.filter(username="admin").update(role=User.Role.ADMIN)

        # ---------- Özet ----------
        self.stdout.write(self.style.SUCCESS("Demo verisi hazır."))
        self.stdout.write("")
        self.stdout.write(f"Tüm hesapların şifresi: {DEMO_PASSWORD}")
        self.stdout.write("")
        for email, description in [
            ("ogrenci1@etu.local", "Öğrenci - aktif stajı ve 4 defter kaydı var"),
            ("ogrenci2@etu.local", "Öğrenci - stajı yok (boş başvuru formu)"),
            ("sirket1@etu.local", "Şirket yetkilisi - Örnek Yazılım A.Ş."),
            ("ogretmen@etu.local", "Öğretim üyesi - ogrenci1'in danışmanı"),
        ]:
            self.stdout.write(f"  {email:<22} {description}")
        self.stdout.write("")
        if admin_updated:
            self.stdout.write("'admin' kullanıcısının rolü admin yapıldı.")
        else:
            self.stdout.write("'admin' kullanıcısı bulunamadı, rol değişikliği yapılmadı.")

    # Kullanıcıyı e-postaya göre bulur ya da oluşturur.
    # Rol ve şifre her çalıştırmada sıfırlanır; böylece demo hesaplarıyla her zaman giriş yapılabilir.
    def get_or_create_user(self, email, username, role, first_name, last_name):
        user, _ = User.objects.get_or_create(
            email=email,
            defaults={"username": username, "first_name": first_name, "last_name": last_name},
        )
        user.role = role
        user.set_password(DEMO_PASSWORD)
        user.save()
        return user

    def get_or_create_entry(self, internship, entry_date, status, content):
        entry, _ = InternshipLogBook.objects.get_or_create(
            internship=internship,
            entry_date=entry_date,
            defaults={"status": status, "content": content},
        )
        return entry

    def get_or_create_decision(self, entry, approver, decision, comment):
        InternshipLogBookApproval.objects.get_or_create(
            log_book=entry,
            approver=approver,
            decision=decision,
            defaults={"comment": comment},
        )
