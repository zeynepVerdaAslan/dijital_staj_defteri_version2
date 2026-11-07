// Backend'deki User.Role değerleriyle (app/models.py) birebir aynı olmalı.
export const ROLES = {
  student: { label: "Öğrenci", path: "/ogrenci" },
  company: { label: "Şirket", path: "/sirket" },
  instructor: { label: "Öğretim Görevlisi", path: "/akademisyen" },
};

// Rolüne göre kullanıcının gideceği sayfa
export function homePathForRole(role) {
  return ROLES[role]?.path ?? "/giris";
}