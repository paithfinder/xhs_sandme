<template>
  <section class="rounded-panel border border-line bg-surface shadow-card">
    <header v-if="title || subtitle || $slots.header" class="flex flex-wrap items-start justify-between gap-3 border-b border-[#efe6da] px-6 py-5">
      <div>
        <h3 v-if="title" class="text-lg font-semibold text-text-main">{{ title }}</h3>
        <p v-if="subtitle" class="mt-1 text-sm text-text-sub">{{ subtitle }}</p>
      </div>
      <slot name="header" />
    </header>
    <div :class="bodyClass">
      <slot />
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    title?: string;
    subtitle?: string;
    padded?: boolean;
  }>(),
  {
    padded: true,
  },
);

const bodyClass = computed(() => (props.padded ? "px-6 py-5" : ""));
</script>
