<template>
  <button
    :type="type"
    :disabled="disabled"
    :class="buttonClass"
    class="inline-flex h-11 items-center justify-center rounded-btn px-5 text-sm font-medium transition duration-200 disabled:cursor-not-allowed disabled:opacity-60"
  >
    <slot />
  </button>
</template>

<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    type?: "button" | "submit" | "reset";
    variant?: "primary" | "secondary" | "ghost";
    disabled?: boolean;
  }>(),
  {
    type: "button",
    variant: "primary",
    disabled: false,
  },
);

const buttonClass = computed(() => {
  if (props.variant === "secondary") {
    return "border border-line bg-surface-alt text-text-main hover:-translate-y-0.5 hover:bg-[#efe4d7]";
  }
  if (props.variant === "ghost") {
    return "border border-transparent bg-transparent text-text-sub hover:-translate-y-0.5 hover:bg-[#f3ebe0]";
  }
  return "bg-primary text-white shadow-card hover:-translate-y-0.5 hover:bg-primary-deep";
});
</script>
