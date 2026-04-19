<template>
  <div class="flex flex-col gap-6">
    <BaseEmpty v-if="error" title="笔记详情加载失败" :description="error" />

    <template v-else-if="note">
      <BaseCard :title="note.title || '未命名笔记'" :subtitle="note.author_nickname || '匿名作者'">
        <div class="flex flex-wrap gap-2">
          <BaseTag tone="primary">{{ note.note_type }}</BaseTag>
          <BaseTag v-if="analysis.brandName" tone="secondary">{{ analysis.brandName }}</BaseTag>
          <BaseTag v-if="analysis.categoryName" tone="neutral">{{ analysis.categoryName }}</BaseTag>
          <BaseTag v-if="analysis.trendTopic" tone="warning">{{ analysis.trendTopic }}</BaseTag>
        </div>

        <div class="mt-5 grid gap-4 md:grid-cols-4">
          <div class="rounded-card bg-[#fff8ef] px-4 py-4">
            <p class="text-sm text-text-sub">点赞</p>
            <p class="mt-2 text-2xl font-semibold text-text-main">{{ formatNumber(note.liked_count) }}</p>
          </div>
          <div class="rounded-card bg-[#f3efe7] px-4 py-4">
            <p class="text-sm text-text-sub">收藏</p>
            <p class="mt-2 text-2xl font-semibold text-text-main">{{ formatNumber(note.collected_count) }}</p>
          </div>
          <div class="rounded-card bg-[#eef4f1] px-4 py-4">
            <p class="text-sm text-text-sub">评论</p>
            <p class="mt-2 text-2xl font-semibold text-text-main">{{ formatNumber(note.comment_count) }}</p>
          </div>
          <div class="rounded-card bg-[#f6efe5] px-4 py-4">
            <p class="text-sm text-text-sub">发布时间</p>
            <p class="mt-2 text-lg font-semibold text-text-main">{{ note.upload_date || "--" }}</p>
          </div>
        </div>

        <div class="mt-6 rounded-card bg-[#fffaf4] px-5 py-5">
          <p class="text-sm font-semibold text-text-main">正文摘要</p>
          <p class="mt-3 whitespace-pre-line text-sm leading-8 text-text-sub">{{ note.main_text }}</p>
        </div>
      </BaseCard>

      <div class="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <BaseCard title="结构化分析" subtitle="基于规则抽取的品牌、品类、功效与主题">
          <div class="grid gap-4">
            <div class="rounded-card bg-[#fff8ef] px-4 py-4">
              <p class="text-sm text-text-sub">关键词摘要</p>
              <p class="mt-2 text-base text-text-main">{{ sentence(analysis.keywordSummary) }}</p>
            </div>
            <div>
              <p class="mb-2 text-sm font-semibold text-text-main">功效词</p>
              <div class="flex flex-wrap gap-2">
                <BaseTag v-for="item in analysis.effectTerms" :key="item" tone="primary">{{ item }}</BaseTag>
                <BaseTag v-if="analysis.effectTerms.length === 0" tone="neutral">暂无</BaseTag>
              </div>
            </div>
            <div>
              <p class="mb-2 text-sm font-semibold text-text-main">肤质 / 问题</p>
              <div class="flex flex-wrap gap-2">
                <BaseTag v-for="item in analysis.skinTypeTerms" :key="item" tone="secondary">{{ item }}</BaseTag>
                <BaseTag v-for="item in analysis.skinIssueTerms" :key="item" tone="warning">{{ item }}</BaseTag>
                <BaseTag v-if="analysis.skinTypeTerms.length + analysis.skinIssueTerms.length === 0" tone="neutral">暂无</BaseTag>
              </div>
            </div>
            <div>
              <p class="mb-2 text-sm font-semibold text-text-main">主题词</p>
              <div class="flex flex-wrap gap-2">
                <BaseTag v-for="item in analysis.topicTerms" :key="item" tone="neutral">{{ item }}</BaseTag>
              </div>
            </div>
          </div>
        </BaseCard>

        <BaseCard title="最新评论样本" subtitle="按点赞和时间综合排序的最新评论">
          <div class="grid gap-3">
            <SampleCommentCard
              v-for="comment in comments"
              :key="comment.comment_id"
              :comment="comment"
            />
          </div>
        </BaseCard>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { getNoteAnalysisApi, getNoteCommentsApi, getNoteDetailApi } from "@/api/modules/notes";
import BaseCard from "@/components/base/BaseCard.vue";
import BaseEmpty from "@/components/base/BaseEmpty.vue";
import BaseTag from "@/components/base/BaseTag.vue";
import SampleCommentCard from "@/components/business/SampleCommentCard.vue";
import type { NoteAnalysis, NoteCommentItem, NoteDetail } from "@/types/api";
import { formatNumber, sentence } from "@/utils/format";

const route = useRoute();

const note = ref<NoteDetail | null>(null);
const analysis = ref<NoteAnalysis>({
  brandName: null,
  categoryName: null,
  productName: null,
  effectTerms: [],
  skinTypeTerms: [],
  skinIssueTerms: [],
  topicTerms: [],
  trendTopic: null,
  sentimentLabel: null,
  sentimentScore: null,
  ocrEnhanced: 0,
  keywordSummary: null,
});
const comments = ref<NoteCommentItem[]>([]);
const error = ref("");

async function loadPage(noteId: string) {
  error.value = "";
  try {
    const [noteResult, analysisResult, commentResult] = await Promise.all([
      getNoteDetailApi(noteId),
      getNoteAnalysisApi(noteId),
      getNoteCommentsApi(noteId),
    ]);
    note.value = noteResult;
    analysis.value = analysisResult;
    comments.value = commentResult;
  } catch (loadError) {
    error.value = "笔记详情暂时无法读取，请检查 note_id 是否存在。";
  }
}

watch(
  () => route.params.id,
  (noteId) => {
    if (typeof noteId === "string") {
      void loadPage(noteId);
    }
  },
  { immediate: true },
);

onMounted(() => {
  const noteId = route.params.id;
  if (typeof noteId === "string" && !note.value) {
    void loadPage(noteId);
  }
});
</script>
