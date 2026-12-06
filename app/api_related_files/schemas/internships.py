from datetime import date, datetime
from ninja import Schema

#front'un gönderdiği giriş şemaları
class InternshipWriteIn(Schema):
    company_id: int
    start_date: date
    end_date: date

#değiştirebiliriz ilerde
class InternshipDecisionIn(Schema):
    comment: str= ""

# çıkış şeması 
#backend in döndürdüğü
class CompanySummaryOut(Schema):
    id: int
    name: str

#öğrenci kısa bilgisi instructor veya şirketteki kısa görünüm
class StudentSummaryOut(Schema):
    id: int
    student_no: str
    first_name: str
    last_name: str

#danışman kısa bilgisi
class AdvisorSummaryOut(Schema):
    id: int
    first_name: str
    last_name: str


#stajın tam görünümü 
class InternshipOut(Schema):
    id : int
    status: str
    start_date: date
    end_date: date
    created_at: datetime
    company: CompanySummaryOut
    student: StudentSummaryOut
    advisor: AdvisorSummaryOut | None= None


# Bir staj başvurusuna verilmiş tek bir karar (onay veya ret)
class InternshipDecisionOut(Schema):
    id: int
    approver_username: str
    approver_role: str
    decision: str
    comment: str
    decided_at: datetime

    @staticmethod
    def resolve_approver_username(obj):
        return obj.approver.username

    @staticmethod
    def resolve_approver_role(obj):
        return obj.approver.role