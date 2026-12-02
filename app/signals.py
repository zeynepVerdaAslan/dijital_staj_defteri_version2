from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from app.models import InternshipLogBookAttachment


# Defter eki veritabanından nereden silinirse silinsin (API, admin,
# bağlı olduğu kaydın silinmesi), diskteki dosyası da silinir.
@receiver(post_delete, sender=InternshipLogBookAttachment)
def delete_attachment_file_from_disk(sender, instance, **kwargs):
    if instance.file:
        transaction.on_commit(lambda: instance.file.delete(save=False))