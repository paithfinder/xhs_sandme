import apiClient from "@/api/client";
import type { SystemStatus } from "@/types/api";

export async function getSystemStatusApi() {
  const { data } = await apiClient.get<SystemStatus>("/system/status");
  return data;
}
