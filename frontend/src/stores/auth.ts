import { defineStore } from "pinia";
import { loginApi, meApi } from "@/api/modules/auth";
import type { AuthLoginPayload, AuthUser } from "@/types/api";

const TOKEN_KEY = "xhs_admin_token";
const USER_KEY = "xhs_admin_user";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: "" as string,
    user: null as AuthUser | null,
    loading: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
  },
  actions: {
    restore() {
      this.token = localStorage.getItem(TOKEN_KEY) ?? "";
      const rawUser = localStorage.getItem(USER_KEY);
      this.user = rawUser ? (JSON.parse(rawUser) as AuthUser) : null;
    },
    persist() {
      localStorage.setItem(TOKEN_KEY, this.token);
      if (this.user) {
        localStorage.setItem(USER_KEY, JSON.stringify(this.user));
      } else {
        localStorage.removeItem(USER_KEY);
      }
    },
    async login(payload: AuthLoginPayload) {
      this.loading = true;
      try {
        const result = await loginApi(payload);
        this.token = result.access_token;
        this.user = result.user;
        this.persist();
        return result;
      } finally {
        this.loading = false;
      }
    },
    async refreshMe() {
      if (!this.token) return null;
      const result = await meApi();
      this.user = result.user;
      this.persist();
      return result.user;
    },
    logout() {
      this.token = "";
      this.user = null;
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
    },
  },
});
