<template>
  <div class="flex flex-col gap-6">
    <BaseEmpty v-if="error" title="情感分析数据加载失败" :description="error" />

    <template v-else>
      <div class="grid gap-6 xl:grid-cols-2">
        <BaseCard title="品牌情感分布" subtitle="正向、中性、负向在不同品牌上的分布">
          <ChartPanel :option="brandOption" :height="340" />
        </BaseCard>
        <BaseCard title="品类情感分布" subtitle="用于说明不同内容品类的口碑结构">
          <ChartPanel :option="categoryOption" :height="340" />
        </BaseCard>
      </div>

      <div class="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <BaseCard title="功效与情感关联" subtitle="功效词维度的情感构成">
          <ChartPanel :option="effectOption" />
        </BaseCard>
        <BaseCard title="情感样本说明" subtitle="选取代表评论支撑口碑分析">
          <div class="grid gap-4 md:grid-cols-2">
            <div>
              <p class="mb-3 text-sm font-semibold text-success">正向样本</p>
              <div class="grid gap-3">
                <SampleCommentCard
                  v-for="item in samples.positive.slice(0, 3)"
                  :key="item.comment_id"
                  :comment="item"
                />
              </div>
            </div>
            <div>
              <p class="mb-3 text-sm font-semibold text-danger">负向样本</p>
              <div class="grid gap-3">
                <SampleCommentCard
                  v-for="item in samples.negative.slice(0, 3)"
                  :key="item.comment_id"
                  :comment="item"
                />
              </div>
            </div>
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
  getSentimentBrandsApi,
  getSentimentCategoriesApi,
  getSentimentEffectsApi,
  getSentimentSamplesApi,
} from "@/api/modules/sentiment";
import BaseCard from "@/components/base/BaseCard.vue";
import BaseEmpty from "@/components/base/BaseEmpty.vue";
import ChartPanel from "@/components/business/ChartPanel.vue";
import SampleCommentCard from "@/components/business/SampleCommentCard.vue";
import type { SentimentBreakdownItem, SentimentSamplesResponse } from "@/types/api";

const brands = ref<SentimentBreakdownItem[]>([]);
const categories = ref<SentimentBreakdownItem[]>([]);
const effects = ref<SentimentBreakdownItem[]>([]);
const samples = ref<SentimentSamplesResponse>({ positive: [], neutral: [], negative: [] });
const error = ref("");

function makeStackedOption(items: SentimentBreakdownItem[]): EChartsOption {
  return {
    color: ["#3f7d58", "#c79a4b", "#c54b4b"],
    tooltip: { trigger: "axis" },
    legend: { bottom: 0, data: ["正向", "中性", "负向"] },
    grid: { top: 20, left: 24, right: 16, bottom: 46, containLabel: true },
    xAxis: { type: "value", splitLine: { lineStyle: { color: "#efe6da" } } },
    yAxis: { type: "category", data: items.map((item) => item.name).reverse() },
    series: [
      { name: "正向", type: "bar", stack: "total", data: items.map((item) => item.positiveCount).reverse() },
      { name: "中性", type: "bar", stack: "total", data: items.map((item) => item.neutralCount).reverse() },
      { name: "负向", type: "bar", stack: "total", data: items.map((item) => item.negativeCount).reverse() },
    ],
  };
}

const brandOption = computed<EChartsOption>(() => makeStackedOption(brands.value));
const categoryOption = computed<EChartsOption>(() => makeStackedOption(categories.value));
const effectOption = computed<EChartsOption>(() => ({
  color: ["#3f7d58", "#c79a4b", "#c54b4b"],
  tooltip: { trigger: "axis" },
  legend: { bottom: 0, data: ["正向", "中性", "负向"] },
  grid: { top: 20, left: 20, right: 20, bottom: 50, containLabel: true },
  xAxis: { type: "category", data: effects.value.map((item) => item.name) },
  yAxis: { type: "value", splitLine: { lineStyle: { color: "#efe6da" } } },
  series: [
    { name: "正向", type: "bar", data: effects.value.map((item) => item.positiveCount) },
    { name: "中性", type: "bar", data: effects.value.map((item) => item.neutralCount) },
    { name: "负向", type: "bar", data: effects.value.map((item) => item.negativeCount) },
  ],
}));

async function loadPage() {
  error.value = "";
  try {
    const [brandResult, categoryResult, effectResult, sampleResult] = await Promise.all([
      getSentimentBrandsApi(),
      getSentimentCategoriesApi(),
      getSentimentEffectsApi(),
      getSentimentSamplesApi(),
    ]);
    brands.value = brandResult;
    categories.value = categoryResult;
    effects.value = effectResult;
    samples.value = sampleResult;
  } catch (loadError) {
    error.value = "后端情感分析数据暂不可用，请确认初始化过程已完成。";
  }
}

onMounted(() => {
  void loadPage();
});
</script>
