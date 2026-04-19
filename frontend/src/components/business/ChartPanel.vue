<template>
  <div ref="containerRef" :style="{ height: `${height}px` }" class="w-full" />
</template>

<script setup lang="ts">
import * as echarts from "echarts";
import { onBeforeUnmount, onMounted, ref, watch } from "vue";

const props = withDefaults(
  defineProps<{
    option: echarts.EChartsOption;
    height?: number;
  }>(),
  {
    height: 320,
  },
);

const containerRef = ref<HTMLDivElement | null>(null);
let chart: echarts.ECharts | null = null;

function renderChart() {
  if (!containerRef.value) return;
  if (!chart) {
    chart = echarts.init(containerRef.value);
  }
  chart.setOption(props.option, true);
}

function resizeChart() {
  chart?.resize();
}

onMounted(() => {
  renderChart();
  window.addEventListener("resize", resizeChart);
});

watch(
  () => props.option,
  () => {
    renderChart();
  },
  { deep: true },
);

onBeforeUnmount(() => {
  window.removeEventListener("resize", resizeChart);
  chart?.dispose();
  chart = null;
});
</script>
