<template>
  <RouterLink :to="`/notes/${comment.note_id}`" class="block rounded-card border border-line bg-surface p-4 transition hover:-translate-y-0.5 hover:shadow-card">
    <div class="flex flex-wrap items-center gap-2">
      <BaseTag :tone="tone">
        {{ labelText }}
      </BaseTag>
      <BaseTag tone="neutral">{{ comment.upload_date }}</BaseTag>
      <BaseTag tone="secondary">赞 {{ comment.like_count_raw || "0" }}</BaseTag>
    </div>
    <p class="mt-3 text-sm leading-7 text-text-main">{{ excerpt }}</p>
    <p class="mt-3 text-xs text-text-sub">{{ comment.nickname || "匿名用户" }}</p>
  </RouterLink>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { RouterLink } from "vue-router";
import BaseTag from "@/components/base/BaseTag.vue";
import type { CommentSampleItem, NoteCommentItem, SentimentSampleItem } from "@/types/api";

const props = defineProps<{
  comment: CommentSampleItem | SentimentSampleItem | NoteCommentItem;
}>();

const rawLabel = computed(
  () => "sentimentLabel" in props.comment ? props.comment.sentimentLabel : undefined,
);

const tone = computed(() => {
  switch (rawLabel.value) {
    case "positive":
      return "success";
    case "negative":
      return "danger";
    case "neutral":
      return "warning";
    default:
      return "neutral";
  }
});

const labelText = computed(() => {
  switch (rawLabel.value) {
    case "positive":
      return "正向";
    case "negative":
      return "负向";
    case "neutral":
      return "中性";
    default:
      return "评论样本";
  }
});

const excerpt = computed(() => {
  if ("excerpt" in props.comment) return props.comment.excerpt;
  return props.comment.content;
});
</script>
