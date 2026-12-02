from django.db import models


from django.contrib.auth.models import AbstractUser
#django hazır kullanıcı şablonunu import etttik
#abstract user şablonunda kullanıcı ası,şifre eposta vs hepsi var

class User(AbstractUser): #user tablosu oluşturuldu
    class Role(models.TextChoices): #role tablosu oluşturuldu
        STUDENT = 'student', 'Öğrenci'
        ADMIN = 'admin', 'Admin'
        COMPANY = 'company', 'Şirket yetkilisi'
        INSTRUCTOR = 'instructor', 'Öğretim üyesi'
#student ->database, öğrenci admin panelinde gözükecek
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
#user tablosunda role sütünu eklendi sütün kullanıcı rolünü ve karakter uzunluğunu tutacak 
#kodla es kaza kullanıcı eklenmek istenirse default öğrenci oalcak


#university tablosu database bulunur şimdilik ten üni var ondan sadece isim ve aktiflik ekelndi
class University(models.Model):
    name = models.CharField(max_length=100, unique=True)
    isActive = models.BooleanField(default=True)

    def __str__(self):
        return self.name
#admin panleindeki listede üni adını döndürür 


class Department(models.Model):
    name = models.CharField(max_length=100)
    university = models.ForeignKey(University, on_delete=models.PROTECT)

#meta class aynı ünide aynı bölümün tekrar eklenmesini engeller
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["university", "name"],
                name="uniq_department_per_university",
            )
        ]
    
    def __str__(self):
        return f"{self.name} - {self.university.name}"


#student tablosu
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    university = models.ForeignKey(University, on_delete=models.PROTECT)
    student_no = models.CharField(max_length=32)
    #uzunluk güncellenmeli!!!!
    #hangi bölüm
    department = models.ForeignKey(Department, on_delete=models.PROTECT)

#aynı ünide aynı öğrenci numarasının tekrar eklenmesini engeller
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["university", "student_no"],
                name="uniq_student_no_per_university",
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.student_no}"


class Instructor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    university = models.ForeignKey(University, on_delete=models.PROTECT)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)

    def __str__(self):
        return f"{self.user.username} - {self.department.name} - {self.university.name}"


class Company(models.Model):
    name = models.CharField(max_length=100, unique=True)
    address = models.TextField(max_length=300)
    phone_number = models.CharField(max_length=20)
    isActive = models.BooleanField(default=True)

    def __str__(self):
        return self.name



class CompanyUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    company = models.ForeignKey(Company, on_delete=models.PROTECT)

    def __str__(self):
        return f"{self.user.username} - {self.company.name}"


class Internship(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Taslak'
        ACTIVE = 'active', 'Devam ediyor'
        COMPLETED = 'completed', 'Tamamlandı'
        CANCELLED = 'cancelled', 'İptal'
        PENDING_COMPANY_APPROVAL = "pending_company_approval", "Şirket onayı bekleniyor"
        PENDING_INSTRUCTOR_APPROVAL = "pending_instructor_approval", "Öğretim üyesi onayı bekleniyor"
        RETURNED_TO_STUDENT = "returned_to_student", "Öğrenciye geri gönderildi"
    class LogbookStatus(models.TextChoices):
        DRAFT = 'draft', 'Taslak'
        PENDING_COMPANY_APPROVAL = 'pending_company_approval', 'Şirket onayı bekleniyor'
        PENDING_INSTRUCTOR_APPROVAL = 'pending_instructor_approval', 'Öğretim üyesi onayı bekleniyor'
        RETURNED_TO_STUDENT = 'returned_to_student', 'Öğrenciye geri gönderildi'
        APPROVED = 'approved', 'Onaylandı'

    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    company = models.ForeignKey(Company, on_delete=models.PROTECT)
    advisor = models.ForeignKey(
        Instructor, on_delete=models.PROTECT, null=True, blank=True
    )
    company_supervisor = models.ForeignKey(
        CompanyUser, on_delete=models.PROTECT, null=True, blank=True
    )
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.DRAFT
    )
    logbook_status = models.CharField(
    max_length=30, choices=LogbookStatus.choices, default=LogbookStatus.DRAFT
)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__gte=models.F('start_date')),
                name='internship_dates_valid',
            )
        ]
    
    def __str__(self):
        return f"{self.student} - {self.company.name}"


#staj defteri onsy tablosu
class InternshipApproval(models.Model):
    internship = models.ForeignKey(Internship, on_delete=models.PROTECT)
    
    #öğrenci stajı onaylayamaz ama backendde de kontrol olmalı api üstünden geçilebilir çünkü
    approver = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role__in': ['instructor', 'company']},
    ) 

    class Decision(models.TextChoices):
        APPROVED = 'approved', 'Onaylandı'
        REJECTED = 'rejected', 'Reddedildi'

    decision = models.CharField(max_length=20, choices=Decision.choices)
    comment = models.TextField(blank=True) #karar verenin açıklaması neden reddedildi onu anlatması için bıraktım
    decided_at = models.DateTimeField(auto_now_add=True) #ne zaman karar verildi

    def __str__(self):
        return f"{self.internship} - {self.get_decision_display()}"



# staj defteri tablosunu ayrı ayarladım çünkğ tutması daha kolay
class InternshipLogBook(models.Model):
    internship = models.ForeignKey(Internship, on_delete=models.PROTECT)
    entry_date = models.DateField()
    content = models.TextField()
    
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Taslak'
        PENDING_COMPANY_APPROVAL = 'pending_company_approval', 'Şirket onayı bekleniyor'
        PENDING_INSTRUCTOR_APPROVAL = 'pending_instructor_approval', 'Öğretim üyesi onayı bekleniyor'
        RETURNED_TO_STUDENT = 'returned_to_student', 'Öğrenciye geri gönderildi'
        APPROVED = 'approved', 'Onaylandı'

    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.DRAFT
    )
 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    def __str__(self):
        return f"{self.internship} - {self.entry_date}"


#staj defteri için eklenti tablosu(kod, ekran görüntüsü, cad çizimleri vs)
class InternshipLogBookAttachment(models.Model):
    logbook_entry = models.ForeignKey(InternshipLogBook, on_delete=models.CASCADE)
    file = models.FileField(upload_to='internship_attachments/') 
    #fileField, dosya yüklemek için kullanılır. hangi tür dosya olduğu fark etmez
    description = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.logbook_entry} - {self.description}"


#staj defterinin günlük onaylanma durumu için ayrı bir tablo oluşturduk. böylece staj defteri onaylanma süreci daha kolay yönetilebilir
class InternshipLogBookApproval(models.Model):
    class Decision(models.TextChoices):
        APPROVED = 'approved', 'Onaylandı'
        REJECTED = 'rejected', 'Reddedildi'

    log_book = models.ForeignKey(InternshipLogBook, on_delete=models.PROTECT)
    approver = models.ForeignKey(User, on_delete=models.PROTECT)
    decision = models.CharField(max_length=20, choices=Decision.choices)
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.log_book} - {self.get_decision_display()}"


#belge talebi ve o durumuiçin ayrı bir tablo oluşturduk. 
class DocumentRequest(models.Model):
    internship = models.ForeignKey(Internship, on_delete=models.PROTECT)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    class Status(models.TextChoices):
        PENDING_COMPANY_APPROVAL = 'pending_company_approval', 'Şirket Onayı Bekleniyor'
        PENDING_INSTRUCTOR_APPROVAL = 'pending_instructor_approval', 'Öğretim Üyesi Onayı Bekleniyor'
        PENDING_STUDENT = 'pending_student', 'Öğrenci bekleniyor'
        RETURNED_TO_STUDENT = 'returned_to_student', 'Öğrenciye Geri Gönderildi'
        RETURNED_TO_COMPANY = 'returned_to_company', 'Şirkete Geri Gönderildi'
        COMPLETED = 'completed', 'Tamamlandı'

    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.PENDING_STUDENT
    )

    created_at = models.DateTimeField(auto_now_add=True) 

    requested_by = models.ForeignKey(
        User, on_delete=models.PROTECT, null=True, blank=True
    )
    def __str__(self):
        return f"{self.internship} - {self.title}"


#belgeye yüklenen dosyaların tutulması
class DocumentFile(models.Model):
    document = models.ForeignKey(DocumentRequest, on_delete=models.CASCADE)
    uploaded_by = models.ForeignKey(User, on_delete=models.PROTECT) 
    file = models.FileField(upload_to='document/%Y/%m/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.document} - {self.uploaded_by.username} - {self.uploaded_at}"


#verilen kararların kaydın
class DocumentReview(models.Model):
    document = models.ForeignKey(DocumentRequest, on_delete=models.PROTECT)
    reviewer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role__in': ['instructor', 'company']},
    )

    class Decision(models.TextChoices):
        APPROVED = 'approved', 'Onaylandı'
        REJECTED = 'rejected', 'Reddedildi'
    decision = models.CharField(max_length=20, choices=Decision.choices)
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.document} - {self.get_decision_display()}"


#staj defterinin kararı
class InternshipLogbookReview(models.Model):
    class Decision(models.TextChoices):
        APPROVED = 'approved', 'Onaylandı'
        REJECTED = 'rejected', 'Reddedildi'

    internship = models.ForeignKey(
        Internship, on_delete=models.PROTECT, related_name='logbook_reviews'
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role__in': ['instructor', 'company']},
    )
    decision = models.CharField(max_length=20, choices=Decision.choices)
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.internship} - {self.get_decision_display()}"




