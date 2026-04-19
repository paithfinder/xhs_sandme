<template>
  <div class="flex flex-col gap-6">
    <BaseEmpty v-if="error" title="统计分析数据加载失败" :description="error" />

    <template v-else>
      <div class="grid gap-6 xl:grid-cols-2">
        <BaseCard title="品类讨论数量" subtitle="规则识别后的主要内容品类">
          <ChartPanel :option="categoryOption" />
        </BaseCard>
        <BaseCard title="功效需求关键词" subtitle="基于文本规则提取的功效表达">
          <ChartPanel :option="effectOption" />
        </BaseCard>
      </div>

      <div class="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <BaseCard title="肤质与问题分布" subtitle="支持答辩时展示用户关注的皮肤条件">
          <div class="grid gap-6 md:grid-cols-2">
            <div>
              <p class="mb-4 text-sm font-semibold text-text-main">肤质分布</p>
              <ChartPanel :option="skinTypeOption" :height="260" />
            </div>
            <div>
              <p class="mb-4 text-sm font-semibold text-text-main">肌肤问题</p>
              <ChartPanel :option="skinIssueOption" :height="260" />
            </div>
          </div>
        </BaseCard>
        <BaseCard title="热门标签" subtitle="当前标签拆分表中的高频标签">
          <div class="flex flex-wrap gap-3">
            <BaseTag v-for="item in tags" :key="item.name" tone="neutral">
              {{ item.name }} · {{ formatNumber(item.noteCount) }}
            </BaseTag>
          </div>
        </BaseCard>
      </div>

      <div class="grid gap-6 xl:grid-cols-2">
        <BaseCard title="品类排行" subtitle="便于对比笔记量与互动量">
          <RankingTable :columns="categoryColumns" :rows="categories as unknown as Record<string, unknown>[]" row-key="name" />
        </BaseCard>
        <BaseCard title="功效关键词排行" subtitle="适合展示用户需求偏好">
          <RankingTable :columns="effectColumns" :rows="effects as unknown as Record<string, unknown>[]" row-key="name" />
        </BaseCard>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { EChartsOption } from "echarts";
import { computed, onMounted, ref } from "vue";
import { getCategoryStatsApi, getEffectStatsApi, getSkinStatsApi, getTagStatsApi } from "@/api/modules/statistics";
import BaseCard from "@/components/base/BaseCard.vue";
import BaseEmpty from "@/components/base/BaseEmpty.vue";
import BaseTag from "@/components/base/BaseTag.vue";
import ChartPanel from "@/components/business/ChartPanel.vue";
import RankingTable from "@/components/business/RankingTable.vue";
import type { CategoryStat, EffectStat, SkinItem, TagStat } from "@/types/api";
import { formatNumber } from "@/utils/format";

const categories = ref<CategoryStat[]>([]);
const effects = ref<EffectStat[]>([]);
const skinTypes = ref<SkinItem[]>([]);
const skinIssues = ref<SkinItem[]>([]);
const tags = ref<TagStat[]>([]);
const error = ref("");

const categoryOption = computed<EChartsOption>(() => makeBarOption(categories.value.map((item) => item.name), categories.value.map((item) => item.noteCount), "#d45c4a"));
const effectOption = computed<EChartsOption>(() => makeBarOption(effects.value.map((item) => item.name), effects.value.map((item) => item.noteCount), "#2f6b66"));
const skinTypeOption = computed<EChartsOption>(() => makePieOption(skinTypes.value.map((item) => ({ name: item.name, value: item.noteCount })), ["#d45c4a", "#c79a4b", "#2f6b66", "#7d8ca3"]));
const skinIssueOption = computed<EChartsOption>(() => makePieOption(skinIssues.value.map((item) => ({ name: item.name, value: item.noteCount })), ["#c54b4b", "#d48b31", "#7a5c61", "#8f6f49"]));

const categoryColumns = [
  { key: "name", label: "品类" },
  { key: "noteCount", label: "笔记数", align: "right" as const, formatter: formatNumber },
  { key: "totalLikes", label: "点赞", align: "right" as const, formatter: formatNumber },
  { key: "avgComments", label: "均评", align: "right" as const, formatter: formatNumber },
];

const effectColumns = [
  { key: "name", label: "功效" },
  { key: "noteCount", label: "笔记数", align: "right" as const, formatter: formatNumber },
  { key: "totalLikes", label: "点赞", align: "right" as const, formatter: formatNumber },
  { key: "totalComments", label: "评论", align: "right" as const, formatter: formatNumber },
];

function makeBarOption(labels: string[], values: number[], color: string): EChartsOption {
  return {
    color: [color],
    tooltip: { trigger: "axis" },
    grid: { top: 20, left: 16, right: 20, bottom: 24, containLabel: true },
    xAxis: { type: "value", splitLine: { lineStyle: { color: "#efe6da" } } },
    yAxis: { type: "category", data: labels.slice().reverse() },
    series: [
      {
        type: "bar",
        data: values.slice().reverse(),
        barWidth: 16,
        itemStyle: { borderRadius: [0, 8, 8, 0] },
      },
    ],
  };
}

function makePieOption(data: { name: string; value: number }[], colors: string[]): EChartsOption {
  return {
    color: colors,
    tooltip: { trigger: "item" },
    legend: { bottom: 0 },
    series: [
      {
        type: "pie",
        radius: ["38%", "65%"],
        data,
      },
    ],
  };
}

async function loadPage() {
  error.value = "";
  try {
    const [categoryResult, effectResult, skinResult, tagResult] = await Promise.all([
      getCategoryStatsApi(),
      getEffectStatsApi(),
      getSkinStatsApi(),
      getTagStatsApi(),
    ]);
    categories.value = categoryResult;
    effects.value = effectResult;
    skinTypes.value = skinResult.skinTypes;
    skinIssues.value = skinResult.skinIssues;
    tags.value = tagResult.slice(0, 18);
  } catch (loadError) {
    error.value = "请确认后端接口可用，或者稍后重新加载页面。";
  }
}

onMounted(() => {
  void loadPage();
});
</script>
