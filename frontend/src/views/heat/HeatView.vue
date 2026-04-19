<template>
  <div class="flex flex-col gap-6">
    <BaseEmpty v-if="error" title="热度分析数据加载失败" :description="error" />

    <template v-else>
      <div class="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <BaseCard title="互动热度趋势" subtitle="按日期聚合的综合热度分数">
          <ChartPanel :option="timelineOption" :height="360" />
        </BaseCard>
        <BaseCard title="笔记类型互动差异" subtitle="不同笔记类型的平均互动表现">
          <ChartPanel :option="noteTypeOption" />
        </BaseCard>
      </div>

      <div class="grid gap-6 xl:grid-cols-2">
        <BaseCard title="品牌热度排行" subtitle="综合点赞、收藏、评论形成热度值">
          <RankingTable :columns="brandColumns" :rows="brands as unknown as Record<string, unknown>[]" row-key="name" />
        </BaseCard>
        <BaseCard title="产品热度排行" subtitle="用于答辩展示代表性产品内容">
          <RankingTable :columns="productColumns" :rows="products as unknown as Record<string, unknown>[]" row-key="name" />
        </BaseCard>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { EChartsOption } from "echarts";
import { computed, onMounted, ref } from "vue";
import { getHeatBrandsApi, getHeatNoteTypesApi, getHeatProductsApi, getHeatTimelineApi } from "@/api/modules/heat";
import BaseCard from "@/components/base/BaseCard.vue";
import BaseEmpty from "@/components/base/BaseEmpty.vue";
import ChartPanel from "@/components/business/ChartPanel.vue";
import RankingTable from "@/components/business/RankingTable.vue";
import type { HeatBrandItem, HeatNoteTypeItem, HeatProductItem, HeatTimelineItem } from "@/types/api";
import { formatNumber } from "@/utils/format";

const brands = ref<HeatBrandItem[]>([]);
const products = ref<HeatProductItem[]>([]);
const noteTypes = ref<HeatNoteTypeItem[]>([]);
const timeline = ref<HeatTimelineItem[]>([]);
const error = ref("");

const timelineOption = computed<EChartsOption>(() => ({
  color: ["#d45c4a", "#2f6b66"],
  tooltip: { trigger: "axis" },
  legend: { data: ["热度分数", "点赞"] },
  grid: { top: 32, left: 24, right: 20, bottom: 32, containLabel: true },
  xAxis: { type: "category", data: timeline.value.map((item) => item.statDate) },
  yAxis: [{ type: "value", splitLine: { lineStyle: { color: "#efe6da" } } }, { type: "value" }],
  series: [
    {
      name: "热度分数",
      type: "line",
      smooth: true,
      data: timeline.value.map((item) => item.heatScore),
    },
    {
      name: "点赞",
      type: "bar",
      yAxisIndex: 1,
      data: timeline.value.map((item) => item.totalLikes),
    },
  ],
}));

const noteTypeOption = computed<EChartsOption>(() => ({
  color: ["#c79a4b", "#2f6b66", "#7d8ca3"],
  tooltip: { trigger: "axis" },
  legend: { bottom: 0, data: ["均赞", "均藏", "均评"] },
  grid: { top: 20, left: 24, right: 16, bottom: 46, containLabel: true },
  xAxis: { type: "category", data: noteTypes.value.map((item) => item.name) },
  yAxis: { type: "value", splitLine: { lineStyle: { color: "#efe6da" } } },
  series: [
    { name: "均赞", type: "bar", data: noteTypes.value.map((item) => item.avgLikes) },
    { name: "均藏", type: "bar", data: noteTypes.value.map((item) => item.avgCollects) },
    { name: "均评", type: "bar", data: noteTypes.value.map((item) => item.avgComments) },
  ],
}));

const brandColumns = [
  { key: "name", label: "品牌" },
  { key: "heatScore", label: "热度值", align: "right" as const, formatter: formatNumber },
  { key: "noteCount", label: "笔记数", align: "right" as const, formatter: formatNumber },
  { key: "totalLikes", label: "点赞", align: "right" as const, formatter: formatNumber },
];

const productColumns = [
  { key: "name", label: "产品 / 标题" },
  { key: "noteCount", label: "笔记数", align: "right" as const, formatter: formatNumber },
  { key: "totalLikes", label: "点赞", align: "right" as const, formatter: formatNumber },
  { key: "totalComments", label: "评论", align: "right" as const, formatter: formatNumber },
];

async function loadPage() {
  error.value = "";
  try {
    const [brandResult, productResult, noteTypeResult, timelineResult] = await Promise.all([
      getHeatBrandsApi(),
      getHeatProductsApi(),
      getHeatNoteTypesApi(),
      getHeatTimelineApi(),
    ]);
    brands.value = brandResult;
    products.value = productResult;
    noteTypes.value = noteTypeResult;
    timeline.value = timelineResult;
  } catch (loadError) {
    error.value = "后端未返回热度分析数据，请稍后重试。";
  }
}

onMounted(() => {
  void loadPage();
});
</script>
