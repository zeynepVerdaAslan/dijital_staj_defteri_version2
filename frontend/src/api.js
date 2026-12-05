// Django API ile konuşan tek yer burası.
// Token'lar tarayıcıda (localStorage) tutulur, her istekte otomatik eklenir.
// Access token'ın süresi dolarsa refresh token ile yenisi alınır ve istek tekrar denenir.

const ACCESS_KEY = "access_token";
const REFRESH_KEY = "refresh_token";

export function getAccessToken() {
  return localStorage.getItem(ACCESS_KEY);
}

export function saveTokens(access, refresh) {
  localStorage.setItem(ACCESS_KEY, access);
  if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

// Django Ninja hata mesajlarını { "detail": "..." } şeklinde döndürür.
async function readError(response) {
  try {
    const data = await response.json();
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail)) return "Gönderilen bilgiler eksik veya hatalı.";
  } catch {
    /* cevap JSON değilse aşağıdaki genel mesaj kullanılır */
  }
  return `Sunucu hatası (${response.status})`;
}

async function refreshAccessToken() {
  const refresh = localStorage.getItem(REFRESH_KEY);
  if (!refresh) return false;

  const response = await fetch("/api/auth/refresh", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refresh }),
  });
  if (!response.ok) return false;

  const data = await response.json();
  saveTokens(data.access_token);
  return true;
}

// Genel istek fonksiyonu. Örnek: apiRequest("/profile/me")
// Dosya yüklemek için body olarak FormData verilebilir:
//   const form = new FormData(); form.append("file", file);
//   apiRequest("/logbook/5/attachments", { method: "POST", body: form })
export async function apiRequest(path, { method = "GET", body, retry = true } = {}) {
  const headers = {};
  const token = getAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  // FormData'da Content-Type'ı tarayıcı kendisi koyar (multipart sınırıyla birlikte).
  const isFormData = body instanceof FormData;
  let requestBody;
  if (isFormData) {
    requestBody = body;
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    requestBody = JSON.stringify(body);
  }

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: requestBody,
  });

  if (response.status === 401 && retry && token) {
    const refreshed = await refreshAccessToken();
    if (refreshed) return apiRequest(path, { method, body, retry: false });
    clearTokens();
  }

  if (!response.ok) {
    const error = new Error(await readError(response));
    error.status = response.status;
    throw error;
  }

  if (response.status === 204) return null;
  return response.json();
}

// Giriş: email + şifre -> kullanıcı bilgisi ve token'lar
export async function loginRequest(email, password) {
  const data = await apiRequest("/auth/login", {
    method: "POST",
    body: { email, password },
    retry: false,
  });
  saveTokens(data.access_token, data.refresh_token);
  return {
    user_id: data.user_id,
    username: data.username,
    email: data.email,
    role: data.role,
  };
}