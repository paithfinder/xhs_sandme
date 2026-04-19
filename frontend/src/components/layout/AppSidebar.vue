<template>
  <aside class="border-b border-line bg-[linear-gradient(180deg,#fff9f2_0%,#fcf5eb_100%)] px-4 py-4 lg:min-h-screen lg:w-[260px] lg:border-b-0 lg:border-r lg:px-5 lg:py-6">
    <div class="flex items-center justify-between gap-4 lg:block">
      <div>
        <p class="page-title text-2xl font-semibold text-text-main">小红书美妆分析平台</p>
        <p class="mt-2 text-sm leading-6 text-text-sub">知性美妆数据台，围绕热度、口碑与趋势构建一体化展示。</p>
      </div>
      <BaseTag tone="primary">Vue 3 + FastAPI</BaseTag>
    </div>

    <nav class="mt-5 grid gap-2 sm:grid-cols-2 lg:mt-8 lg:grid-cols-1">
      <RouterLink
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="group rounded-card border border-transparent px-4 py-3 transition"
        :class="route.path === item.to ? 'border-line bg-surface shadow-card' : 'hover:border-line hover:bg-[#fff8ef]'"
      >
        <p class="text-sm font-semibold text-text-main">{{ item.label }}</p>
        <p class="mt-1 text-xs leading-5 text-text-sub">{{ item.description }}</p>
      </RouterLink>
    </nav>

    <div class="mt-5 flex items-center justify-between gap-3 rounded-card border border-line bg-surface px-4 py-4 lg:mt-8">
      <div>
        <p class="text-sm font-semibold text-text-main">{{ authStore.user?.displayName ?? "平台管理员" }}</p>
        <p class="text-xs text-text-sub">{{ authStore.user?.username ?? "admin" }}</p>
      </div>
      <BaseButton variant="ghost" @click="handleLogout">退出</BaseButton>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { useRoute, useRouter, RouterLink } from "vue-router";
import BaseButton from "@/components/base/BaseButton.vue";
import BaseTag from "@/components/base/BaseTag.vue";
import { useAuthStore } from "@/stores/auth";

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();

const navItems = [
  { to: "/dashboard", label: "平台概览", description: "指标卡、时间趋势与核心榜单" },
  { to: "/statistics", label: "统计分析", description: "品类、功效、肤质和标签热度" },
  { to: "/heat", label: "热度分析", description: "品牌与产品互动热度表现" },
  { to: "/sentiment", label: "情感分析", description: "口碑正负面分布与样本" },
  { to: "/trends", label: "趋势洞察", description: "OCR 增强、主题演化与证据链" },
];

function handleLogout() {
  authStore.logout();
  router.push({ name: "login" });
}
</script>
