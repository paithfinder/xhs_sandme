<template>
  <span :class="tagClass" class="inline-flex items-center rounded-full px-3 py-1 text-xs font-medium">
    <slot />
  </span>
</template>

<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    tone?: "primary" | "secondary" | "neutral" | "warning" | "success" | "danger";
  }>(),
  {
    tone: "neutral",
  },
);

const tagClass = computed(() => {
  switch (props.tone) {
    case "primary":
      return "bg-[rgba(212,92,74,0.12)] text-primary";
    case "secondary":
      return "bg-[rgba(47,107,102,0.12)] text-secondary";
    case "warning":
      return "bg-[rgba(212,139,49,0.12)] text-warning";
    case "success":
      return "bg-[rgba(63,125,88,0.12)] text-success";
    case "danger":
      return "bg-[rgba(197,75,75,0.12)] text-danger";
    default:
      return "bg-[#f3ebe0] text-text-sub";
  }
});
</script>
