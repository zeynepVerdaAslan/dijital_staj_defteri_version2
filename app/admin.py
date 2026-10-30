from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (User, University, Department, Student, Instructor, Company, 
                     CompanyUser , Internship, InternshipLogBook 
                    ,InternshipLogBookAttachment, InternshipLogBookApproval, 
                    InternshipApproval, DocumentRequest, DocumentFile, DocumentFile, 
                    DocumentReview,InternshipLogbookReview) 

class CustomUserAdmin(UserAdmin):
    # Hazır UserAdmin'in tüm özelliklerini miras alıyoruz,
    # sadece role alanını ekleyeceğimiz yerleri değiştiriyoruz.

    # Kullanıcı LİSTESİ sayfasındaki sütunlar.
    # 'role' ekli, böylece kimin ha ngi rolde olduğu listede görünür.
    list_display = ['username', 'email', 'first_name', 'last_name', 'role']

    # Kullanıcı DÜZENLEME sayfasının bölümleri.
    # Hazır bölümlerin sonuna "Rol" başlıklı yeni bir bölüm ekliyoruz.
    fieldsets = UserAdmin.fieldsets + (
        ("Rol", {'fields': ('role',)}),
    )

    # YENİ KULLANICI EKLEME sayfasının bölümleri.
    # Aynı bölümü buraya da ekliyoruz, yoksa kullanıcı oluştururken rol seçilemez.
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Rol", {'fields': ('role',)}),
    )


# User modelini admin paneline, hazır UserAdmin yerine
# bizim özelleştirdiğimiz CustomUserAdmin ile kaydediyoruz.
admin.site.register(User, CustomUserAdmin)
admin.site.register(University)
admin.site.register(Department)
admin.site.register(Student)
admin.site.register(Instructor)
admin.site.register(Company)
admin.site.register(CompanyUser)
admin.site.register(Internship)
admin.site.register(InternshipLogBook)
admin.site.register(InternshipLogBookAttachment)
admin.site.register(InternshipLogBookApproval)
admin.site.register(DocumentRequest)
admin.site.register(DocumentFile)

class InternshipApprovalAdmin(admin.ModelAdmin):
    list_display = ['internship', 'approver', 'decision', 'decided_at']


admin.site.register(InternshipApproval, InternshipApprovalAdmin)

admin.site.register(DocumentReview)
admin.site.register(InternshipLogbookReview)
