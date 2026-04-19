import { createRouter, createWebHistory } from "vue-router";
import { pinia } from "@/stores";
import { useAuthStore } from "@/stores/auth";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/login",
      component: () => import("@/layouts/AuthLayout.vue"),
      meta: { guestOnly: true },
      children: [
        {
          path: "",
          name: "login",
          component: () => import("@/views/auth/LoginView.vue"),
          meta: { title: "登录", subtitle: "平台入口与基础认证" },
        },
      ],
    },
    {
      path: "/",
      component: () => import("@/layouts/MainLayout.vue"),
      meta: { requiresAuth: true },
      children: [
        {
          path: "",
          redirect: "/dashboard",
        },
        {
          path: "/dashboard",
          name: "dashboard",
          component: () => import("@/views/dashboard/DashboardView.vue"),
          meta: { title: "平台概览", subtitle: "关键指标、趋势与总览洞察" },
        },
        {
          path: "/statistics",
          name: "statistics",
          component: () => import("@/views/statistics/StatisticsView.vue"),
          meta: { title: "统计分析", subtitle: "品类、功效、肤质与标签统计" },
        },
        {
          path: "/heat",
          name: "heat",
          component: () => import("@/views/heat/HeatView.vue"),
          meta: { title: "热度分析", subtitle: "品牌、产品与互动热度表现" },
        },
        {
          path: "/sentiment",
          name: "sentiment",
          component: () => import("@/views/sentiment/SentimentView.vue"),
          meta: { title: "情感分析", subtitle: "品牌、品类与功效相关口碑倾向" },
        },
        {
          path: "/trends",
          name: "trends",
          component: () => import("@/views/trends/TrendsView.vue"),
          meta: { title: "趋势洞察", subtitle: "OCR 增强、主题演化与证据样本" },
        },
        {
          path: "/notes/:id",
          name: "note-detail",
          component: () => import("@/views/notes/NoteDetailView.vue"),
          meta: { title: "笔记详情", subtitle: "笔记正文、分析标签与评论样本" },
        },
      ],
    },
  ],
  scrollBehavior() {
    return { top: 0 };
  },
});

router.beforeEach(async (to) => {
  const authStore = useAuthStore(pinia);
  if (!authStore.token) {
    authStore.restore();
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: "login", query: { redirect: to.fullPath } };
  }
  if (to.meta.guestOnly && authStore.isAuthenticated) {
    return { name: "dashboard" };
  }
  return true;
});

export default router;
