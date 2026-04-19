<template>
  <div class="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
    <article
      v-for="metric in metrics"
      :key="metric.key"
      class="rounded-panel border border-line bg-surface px-5 py-5 shadow-card"
    >
      <p class="text-sm text-text-sub">{{ metric.label }}</p>
      <p class="mt-3 text-3xl font-semibold text-text-main">{{ formatNumber(metric.value) }}</p>
      <p class="mt-3 text-sm text-text-sub">{{ metric.hint }}</p>
    </article>
  </div>
</template>

<script setup lang="ts">
import type { MetricCard } from "@/types/api";
import { formatNumber } from "@/utils/format";

defineProps<{
  metrics: MetricCard[];
}>();
</script>
