<template>
  <div class="flex flex-col gap-6">
    <BaseEmpty v-if="error" title="趋势洞察数据加载失败" :description="error" />

    <template v-else>
      <div class="grid gap-4 md:grid-cols-3">
        <BaseCard title="OCR 覆盖笔记" padded>
          <p class="text-3xl font-semibold text-text-main">{{ formatNumber(ocrSummary?.ocrNotes ?? 0) }}</p>
          <p class="mt-2 text-sm text-text-sub">含 OCR 原始或修复文本的笔记数量</p>
        </BaseCard>
        <BaseCard title="OCR 增强笔记" padded>
          <p class="text-3xl font-semibold text-text-main">{{ formatNumber(ocrSummary?.enhancedNotes ?? 0) }}</p>
          <p class="mt-2 text-sm text-text-sub">结构化分析中由 OCR 补充的样本数</p>
        </BaseCard>
        <BaseCard title="增强覆盖率" padded>
          <p class="text-3xl font-semibold text-text-main">{{ formatPercent(ocrSummary?.coverageRate ?? 0) }}</p>
          <p class="mt-2 text-sm text-text-sub">OCR 内容对规则识别的增益比例</p>
        </BaseCard>
      </div>

      <BaseCard title="主题演化趋势" subtitle="按日期追踪主要趋势主题的变化">
        <ChartPanel :option="topicOption" :height="360" />
      </BaseCard>

      <div class="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <BaseCard title="典型笔记样本" subtitle="热度较高且具备结构化摘要的笔记">
          <div class="grid gap-4">
            <SampleNoteCard v-for="note in noteSamples" :key="note.note_id" :note="note" />
          </div>
        </BaseCard>
        <BaseCard title="典型评论样本" subtitle="带有情感标签和点赞表现的评论样本">
          <div class="grid gap-3">
            <SampleCommentCard
              v-for="comment in commentSamples"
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
import type { EChartsOption } from "echarts";
import { computed, onMounted, ref } from "vue";
import {
  getOcrSummaryApi,
  getTopicTimelineApi,
  getTrendCommentSamplesApi,
  getTrendNoteSamplesApi,
} from "@/api/modules/trends";
import BaseCard from "@/components/base/BaseCard.vue";
import BaseEmpty from "@/components/base/BaseEmpty.vue";
import ChartPanel from "@/components/business/ChartPanel.vue";
import SampleCommentCard from "@/components/business/SampleCommentCard.vue";
import SampleNoteCard from "@/components/business/SampleNoteCard.vue";
import type { CommentSampleItem, NoteSampleItem, OcrSummary, TopicTimelineItem } from "@/types/api";
import { formatNumber, formatPercent } from "@/utils/format";

const ocrSummary = ref<OcrSummary | null>(null);
const topicTimeline = ref<TopicTimelineItem[]>([]);
const noteSamples = ref<NoteSampleItem[]>([]);
const commentSamples = ref<CommentSampleItem[]>([]);
const error = ref("");

const topicOption = computed<EChartsOption>(() => {
  const topTopics = Array.from(
    topicTimeline.value.reduce((accumulator, item) => {
      accumulator.set(item.topic, (accumulator.get(item.topic) ?? 0) + item.noteCount);
      return accumulator;
    }, new Map<string, number>()),
  )
    .sort((a, b) => b[1] - a[1])
    .slice(0, 4)
    .map(([topic]) => topic);

  const dates = Array.from(new Set(topicTimeline.value.map((item) => item.statDate)));
  const series: EChartsOption["series"] = topTopics.map((topic) => ({
    name: topic,
    type: "line" as const,
    smooth: true,
    data: dates.map(
      (date) => topicTimeline.value.find((item) => item.statDate === date && item.topic === topic)?.noteCount ?? 0,
    ),
  }));

  return {
    color: ["#d45c4a", "#2f6b66", "#c79a4b", "#7d8ca3"],
    tooltip: { trigger: "axis" },
    legend: { data: topTopics, bottom: 0 },
    grid: { top: 24, left: 24, right: 20, bottom: 48, containLabel: true },
    xAxis: { type: "category", data: dates },
    yAxis: { type: "value", splitLine: { lineStyle: { color: "#efe6da" } } },
    series,
  };
});

async function loadPage() {
  error.value = "";
  try {
    const [ocrResult, topicResult, noteResult, commentResult] = await Promise.all([
      getOcrSummaryApi(),
      getTopicTimelineApi(),
      getTrendNoteSamplesApi(),
      getTrendCommentSamplesApi(),
    ]);
    ocrSummary.value = ocrResult;
    topicTimeline.value = topicResult;
    noteSamples.value = noteResult;
    commentSamples.value = commentResult;
  } catch (loadError) {
    error.value = "趋势洞察接口暂不可用，请确认分析缓存已构建完成。";
  }
}

onMounted(() => {
  void loadPage();
});
</script>
