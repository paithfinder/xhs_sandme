<template>
  <header class="rounded-panel border border-line bg-surface px-5 py-4 shadow-card">
    <div class="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
      <div>
        <p class="page-title text-3xl font-semibold text-text-main">{{ title }}</p>
        <p class="mt-2 text-sm text-text-sub">{{ subtitle }}</p>
      </div>
      <div class="flex flex-wrap items-center gap-3">
        <BaseTag :tone="analysisTone">
          {{ analysisText }}
        </BaseTag>
        <BaseTag tone="secondary">
          {{ todayLabel }}
        </BaseTag>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed } from "vue";
import BaseTag from "@/components/base/BaseTag.vue";
import { useAppStore } from "@/stores/app";

defineProps<{
  title: string;
  subtitle: string;
}>();

const appStore = useAppStore();

const analysisText = computed(() => {
  if (appStore.systemStatus?.analysisReady) {
    return `分析缓存已就绪 · ${appStore.systemStatus.noteAnalysisCount} 条笔记分析`;
  }
  return "分析缓存待准备";
});

const analysisTone = computed(() => (appStore.systemStatus?.analysisReady ? "success" : "warning"));
const todayLabel = new Intl.DateTimeFormat("zh-CN", {
  year: "numeric",
  month: "long",
  day: "numeric",
}).format(new Date());
</script>
