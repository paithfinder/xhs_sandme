import axios from "axios";
import { pinia } from "@/stores";
import { useAuthStore } from "@/stores/auth";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api",
  timeout: 30000,
});

apiClient.interceptors.request.use((config) => {
  const authStore = useAuthStore(pinia);
  if (authStore.token) {
    config.headers.Authorization = `Bearer ${authStore.token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      const authStore = useAuthStore(pinia);
      authStore.logout();
    }
    return Promise.reject(error);
  },
);

export default apiClient;
