<template>
  <div class="flex flex-col gap-6">
    <BaseEmpty v-if="error" title="首页数据加载失败" :description="error" />

    <template v-else>
      <MetricStrip v-if="overview" :metrics="overview.metrics" />

      <div class="grid gap-6 xl:grid-cols-[1.45fr_0.95fr]">
        <BaseCard title="笔记发布时间趋势" subtitle="按发布时间统计的笔记量与互动量走势">
          <ChartPanel :option="trendOption" :height="360" />
        </BaseCard>
        <BaseCard title="数据摘要" subtitle="当前库中的时间跨度、作者覆盖与互动均值">
          <div v-if="overview" class="grid gap-4 sm:grid-cols-2">
            <div class="rounded-card bg-[#fff8ef] px-4 py-4">
              <p class="text-sm text-text-sub">时间跨度</p>
              <p class="mt-2 text-lg font-semibold text-text-main">
                {{ overview.summary.dateRange.startDate }} 至 {{ overview.summary.dateRange.endDate }}
              </p>
            </div>
            <div class="rounded-card bg-[#f3efe7] px-4 py-4">
              <p class="text-sm text-text-sub">作者覆盖</p>
              <p class="mt-2 text-lg font-semibold text-text-main">{{ formatNumber(overview.summary.authors) }}</p>
            </div>
            <div class="rounded-card bg-[#f5eee3] px-4 py-4">
              <p class="text-sm text-text-sub">标签去重数</p>
              <p class="mt-2 text-lg font-semibold text-text-main">{{ formatNumber(overview.summary.tags) }}</p>
            </div>
            <div class="rounded-card bg-[#eef4f1] px-4 py-4">
              <p class="text-sm text-text-sub">平均点赞 / 收藏</p>
              <p class="mt-2 text-lg font-semibold text-text-main">
                {{ formatNumber(overview.summary.avgLikes) }} / {{ formatNumber(overview.summary.avgCollects) }}
              </p>
            </div>
          </div>
        </BaseCard>
      </div>

      <div class="grid gap-6 xl:grid-cols-2">
        <BaseCard title="热门品牌 Top 6" subtitle="按综合互动表现排序">
          <ChartPanel :option="brandOption" />
        </BaseCard>
        <BaseCard title="热门品类 Top 6" subtitle="按笔记覆盖与互动表现排序">
          <ChartPanel :option="categoryOption" />
        </BaseCard>
      </div>

      <div class="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <BaseCard title="情感分布" subtitle="基于规则识别后的正中负向比例">
          <ChartPanel :option="sentimentOption" />
        </BaseCard>
        <BaseCard title="品牌榜单" subtitle="便于答辩展示的核心对比列表">
          <RankingTable :columns="brandColumns" :rows="topBrands as unknown as Record<string, unknown>[]" row-key="name" />
        </BaseCard>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { EChartsOption } from "echarts";
import { computed, onMounted, ref } from "vue";
import BaseCard from "@/components/base/BaseCard.vue";
import BaseEmpty from "@/components/base/BaseEmpty.vue";
import ChartPanel from "@/components/business/ChartPanel.vue";
import RankingTable from "@/components/business/RankingTable.vue";
import MetricStrip from "@/components/layout/MetricStrip.vue";
import {
  getDashboardOverviewApi,
  getDashboardSentimentSummaryApi,
  getDashboardTopBrandsApi,
  getDashboardTopCategoriesApi,
  getDashboardTrendApi,
} from "@/api/modules/dashboard";
import type { DashboardOverview, DashboardSentimentItem, DashboardTopItem, TrendPoint } from "@/types/api";
import { formatNumber } from "@/utils/format";

const overview = ref<DashboardOverview | null>(null);
const trend = ref<TrendPoint[]>([]);
const topBrands = ref<DashboardTopItem[]>([]);
const topCategories = ref<DashboardTopItem[]>([]);
const sentiment = ref<DashboardSentimentItem[]>([]);
const error = ref("");

const trendOption = computed<EChartsOption>(() => ({
  color: ["#d45c4a", "#2f6b66", "#c79a4b"],
  tooltip: { trigger: "axis" },
  legend: { data: ["笔记数", "点赞", "收藏"] },
  grid: { top: 48, left: 24, right: 20, bottom: 32, containLabel: true },
  xAxis: {
    type: "category",
    data: trend.value.map((item) => item.statDate),
    axisLine: { lineStyle: { color: "#d7c8b7" } },
  },
  yAxis: [
    {
      type: "value",
      splitLine: { lineStyle: { color: "#efe6da" } },
    },
    {
      type: "value",
      splitLine: { show: false },
    },
  ],
  series: [
    {
      name: "笔记数",
      type: "line",
      smooth: true,
      data: trend.value.map((item) => item.noteCount),
    },
    {
      name: "点赞",
      type: "bar",
      yAxisIndex: 1,
      data: trend.value.map((item) => item.totalLikes),
    },
    {
      name: "收藏",
      type: "line",
      smooth: true,
      yAxisIndex: 1,
      data: trend.value.map((item) => item.totalCollects),
    },
  ],
}));

const brandOption = computed<EChartsOption>(() => ({
  color: ["#d45c4a"],
  tooltip: { trigger: "axis" },
  grid: { top: 20, left: 16, right: 16, bottom: 24, containLabel: true },
  xAxis: { type: "value", splitLine: { lineStyle: { color: "#efe6da" } } },
  yAxis: {
    type: "category",
    data: topBrands.value.map((item) => item.name).reverse(),
  },
  series: [
    {
      type: "bar",
      data: topBrands.value.map((item) => item.totalLikes + item.totalCollects * 2 + item.totalNoteComments * 3).reverse(),
      barWidth: 18,
      itemStyle: { borderRadius: [0, 8, 8, 0] },
    },
  ],
}));

const categoryOption = computed<EChartsOption>(() => ({
  color: ["#2f6b66"],
  tooltip: { trigger: "axis" },
  grid: { top: 20, left: 16, right: 16, bottom: 24, containLabel: true },
  xAxis: { type: "value", splitLine: { lineStyle: { color: "#efe6da" } } },
  yAxis: {
    type: "category",
    data: topCategories.value.map((item) => item.name).reverse(),
  },
  series: [
    {
      type: "bar",
      data: topCategories.value.map((item) => item.noteCount).reverse(),
      barWidth: 18,
      itemStyle: { borderRadius: [0, 8, 8, 0] },
    },
  ],
}));

const sentimentOption = computed<EChartsOption>(() => ({
  color: ["#3f7d58", "#c79a4b", "#c54b4b"],
  tooltip: { trigger: "item" },
  legend: { bottom: 0 },
  series: [
    {
      type: "pie",
      radius: ["42%", "68%"],
      center: ["50%", "46%"],
      data: sentiment.value.map((item) => ({
        name: item.label === "positive" ? "正向" : item.label === "negative" ? "负向" : "中性",
        value: item.value,
      })),
      label: { formatter: "{b}\n{d}%" },
    },
  ],
}));

const brandColumns = [
  { key: "name", label: "品牌" },
  { key: "noteCount", label: "笔记数", align: "right" as const, formatter: formatNumber },
  {
    key: "totalLikes",
    label: "点赞",
    align: "right" as const,
    formatter: formatNumber,
  },
  {
    key: "totalNoteComments",
    label: "评论",
    align: "right" as const,
    formatter: formatNumber,
  },
];

async function loadPage() {
  error.value = "";
  try {
    const [overviewResult, trendResult, brandResult, categoryResult, sentimentResult] = await Promise.all([
      getDashboardOverviewApi(),
      getDashboardTrendApi(),
      getDashboardTopBrandsApi(),
      getDashboardTopCategoriesApi(),
      getDashboardSentimentSummaryApi(),
    ]);
    overview.value = overviewResult;
    trend.value = trendResult;
    topBrands.value = brandResult;
    topCategories.value = categoryResult;
    sentiment.value = sentimentResult;
  } catch (loadError) {
    error.value = "请确认后端服务已启动，并且分析缓存已经完成初始化。";
  }
}

onMounted(() => {
  void loadPage();
});
</script>
