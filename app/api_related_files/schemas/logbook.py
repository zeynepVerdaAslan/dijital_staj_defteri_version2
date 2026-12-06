from datetime import date, datetime
import os

from ninja import Schema


# Öğrencinin kayıt oluştururken / düzenlerken gönderdiği veri
class LogbookEntryWriteIn(Schema):
    entry_date: date
    content: str


# Frontend'e dönen günlük kayıt
class LogbookEntryOut(Schema):
    id: int
    internship_id: int
    entry_date: date
    content: str
    status: str
    created_at: datetime
    updated_at: datetime


# Şirket veya hocanın onay/ret isteğinde gönderdiği veri
class LogbookDecisionIn(Schema):
    comment: str = ""


# Bir defter kaydına verilmiş tek bir karar (onay veya ret)
class LogbookDecisionOut(Schema):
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


# Defter kaydına eklenmiş bir dosya
class LogbookAttachmentOut(Schema):
    id: int
    file_url: str
    file_name: str
    description: str

    @staticmethod
    def resolve_file_url(obj):
        return obj.file.url

    @staticmethod
    def resolve_file_name(obj):
        return os.path.basename(obj.file.name)


# Onay bekleyen kayıt: normal kayıt bilgileri + kaydın hangi öğrenciye ait olduğu
class LogbookPendingEntryOut(LogbookEntryOut):
    student_no: str
    student_first_name: str
    student_last_name: str

    @staticmethod
    def resolve_student_no(obj):
        return obj.internship.student.student_no

    @staticmethod
    def resolve_student_first_name(obj):
        return obj.internship.student.user.first_name

    @staticmethod
    def resolve_student_last_name(obj):
        return obj.internship.student.user.last_name