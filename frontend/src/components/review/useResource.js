import { useEffect, useState } from "react";
import { apiRequest } from "../../api";

// Önceki seçime ait yanıtın yeni seçimin ekranında görünmesini engeller.
export default function useResource(path, revision) {
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (!path) return;
    let ignore = false;
    apiRequest(path)
      .then((data) => {
        if (!ignore) setResult({ path, revision, data, error: null });
      })
      .catch((error) => {
        if (!ignore) setResult({ path, revision, data: null, error });
      });
    return () => { ignore = true; };
  }, [path, revision]);

  if (!path) return { data: null, error: null, loading: false };
  if (result?.path !== path || result?.revision !== revision) {
    return { data: null, error: null, loading: true };
  }
  return { ...result, loading: false };
}
