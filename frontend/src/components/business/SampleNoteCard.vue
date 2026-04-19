<template>
  <RouterLink :to="`/notes/${note.note_id}`" class="block rounded-panel border border-line bg-surface p-5 shadow-card transition hover:-translate-y-1 hover:shadow-hover">
    <div class="flex flex-wrap items-center gap-2">
      <BaseTag tone="primary">{{ note.trend_topic ?? "妆容分享" }}</BaseTag>
      <BaseTag tone="secondary">{{ note.note_type }}</BaseTag>
      <BaseTag v-if="note.brand_name" tone="neutral">{{ note.brand_name }}</BaseTag>
    </div>
    <h3 class="mt-4 text-lg font-semibold leading-7 text-text-main">{{ note.title || "未命名笔记" }}</h3>
    <p class="mt-3 line-clamp-4 text-sm leading-7 text-text-sub">{{ note.excerpt }}</p>
    <div class="mt-4 flex flex-wrap items-center gap-4 text-sm text-text-sub">
      <span>{{ note.author_nickname || "匿名作者" }}</span>
      <span>{{ note.upload_date || "--" }}</span>
      <span>赞 {{ formatNumber(note.liked_count) }}</span>
      <span>藏 {{ formatNumber(note.collected_count) }}</span>
      <span>评 {{ formatNumber(note.comment_count) }}</span>
    </div>
  </RouterLink>
</template>

<script setup lang="ts">
import { RouterLink } from "vue-router";
import BaseTag from "@/components/base/BaseTag.vue";
import type { NoteSampleItem } from "@/types/api";
import { formatNumber } from "@/utils/format";

defineProps<{
  note: NoteSampleItem;
}>();
</script>
