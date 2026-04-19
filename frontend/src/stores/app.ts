import { defineStore } from "pinia";
import { getSystemStatusApi } from "@/api/modules/system";
import type { SystemStatus } from "@/types/api";

export const useAppStore = defineStore("app", {
  state: () => ({
    systemStatus: null as SystemStatus | null,
    statusLoading: false,
  }),
  actions: {
    async loadSystemStatus() {
      this.statusLoading = true;
      try {
        this.systemStatus = await getSystemStatusApi();
        return this.systemStatus;
      } finally {
        this.statusLoading = false;
      }
    },
  },
});
