// Backend'den gelen durum kodlarının Türkçe karşılıkları.
// Kodlar app/models.py içindeki TextChoices değerleriyle birebir aynı olmalı.

export const INTERNSHIP_STATUS = {
  draft: "Taslak",
  pending_company_approval: "Şirket onayı bekleniyor",
  pending_instructor_approval: "Öğretim üyesi onayı bekleniyor",
  returned_to_student: "Düzeltme istendi",
  active: "Devam ediyor",
  completed: "Tamamlandı",
  cancelled: "İptal edildi",
};

export const LOGBOOK_STATUS = {
  draft: "Taslak",
  pending_company_approval: "Şirket onayı bekleniyor",
  pending_instructor_approval: "Öğretim üyesi onayı bekleniyor",
  returned_to_student: "Düzeltme istendi",
  approved: "Onaylandı",
};

export const DECISION = {
  approved: "Onayladı",
  rejected: "Reddetti",
};

export const APPROVER_ROLE = {
  company: "Şirket yetkilisi",
  instructor: "Öğretim üyesi",
  admin: "Yönetici",
};

// Öğrencinin düzenleyip gönderebildiği durumlar (başvuru ve defter kaydı için aynı).
export const EDITABLE_STATUSES = ["draft", "returned_to_student"];

// "2026-12-05" -> "05.12.2026" (saat dilimi kaymasın diye elle bölünür)
export function formatDate(value) {
  if (!value) return "";
  const [year, month, day] = value.slice(0, 10).split("-");
  return `${day}.${month}.${year}`;
}

// ISO tarih-saat -> "05.12.2026 14:30"
export function formatDateTime(value) {
  if (!value) return "";
  return new Date(value).toLocaleString("tr-TR", {
    day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit",
  });
}

// Bugünün yerel tarihi "YYYY-MM-DD" biçiminde
export function todayIso() {
  const now = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}
