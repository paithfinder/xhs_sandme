<template>
  <div class="rounded-card border border-dashed border-line bg-[#fffaf4] px-6 py-10 text-center">
    <p class="text-base font-semibold text-text-main">{{ title }}</p>
    <p class="mt-2 text-sm leading-6 text-text-sub">{{ description }}</p>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title: string;
  description: string;
}>();
</script>
