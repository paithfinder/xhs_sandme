<template>
  <BaseTable :columns="columns" :rows="rows" :row-key="rowKey" />
</template>

<script setup lang="ts">
import BaseTable, { type TableColumn } from "@/components/base/BaseTable.vue";

defineProps<{
  columns: TableColumn[];
  rows: Record<string, unknown>[];
  rowKey?: string;
}>();
</script>
