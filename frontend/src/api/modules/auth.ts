import apiClient from "@/api/client";
import type { AuthLoginPayload, AuthLoginResponse, AuthMeResponse } from "@/types/api";

export async function loginApi(payload: AuthLoginPayload) {
  const { data } = await apiClient.post<AuthLoginResponse>("/auth/login", payload);
  return data;
}

export async function meApi() {
  const { data } = await apiClient.get<AuthMeResponse>("/auth/me");
  return data;
}
