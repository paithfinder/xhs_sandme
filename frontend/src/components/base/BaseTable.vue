<template>
  <div class="overflow-hidden rounded-card border border-line">
    <div class="overflow-x-auto">
      <table class="min-w-full border-collapse">
        <thead class="bg-[#f6efe5]">
          <tr>
            <th
              v-for="column in columns"
              :key="column.key"
              :class="column.align === 'right' ? 'text-right' : 'text-left'"
              class="px-4 py-3 text-xs font-semibold uppercase tracking-[0.08em] text-text-sub"
            >
              {{ column.label }}
            </th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[#f0e7db] bg-surface">
          <tr v-for="(row, rowIndex) in rows" :key="rowKey ? String(row[rowKey]) : `${rowIndex}`" class="transition hover:bg-[#fff8ef]">
            <td
              v-for="column in columns"
              :key="column.key"
              :class="column.align === 'right' ? 'text-right' : 'text-left'"
              class="px-4 py-3 text-sm text-text-main"
            >
              {{ column.formatter ? column.formatter(row[column.key], row) : row[column.key] ?? "--" }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
export interface TableColumn {
  key: string;
  label: string;
  align?: "left" | "right";
  formatter?: (value: unknown, row: Record<string, unknown>) => string | number;
}

defineProps<{
  columns: TableColumn[];
  rows: Record<string, unknown>[];
  rowKey?: string;
}>();
</script>
