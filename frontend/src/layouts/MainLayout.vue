<template>
  <div class="min-h-screen lg:grid lg:grid-cols-[260px_minmax(0,1fr)]">
    <AppSidebar />
    <div class="min-w-0">
      <PageContainer>
        <AppHeader :title="pageTitle" :subtitle="pageSubtitle" />
        <RouterView />
      </PageContainer>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import { RouterView, useRoute } from "vue-router";
import AppHeader from "@/components/layout/AppHeader.vue";
import AppSidebar from "@/components/layout/AppSidebar.vue";
import PageContainer from "@/components/layout/PageContainer.vue";
import { useAppStore } from "@/stores/app";

const route = useRoute();
const appStore = useAppStore();

const pageTitle = computed(() => String(route.meta.title ?? "小红书美妆分析平台"));
const pageSubtitle = computed(() => String(route.meta.subtitle ?? "基于离线分析结果的可视化平台"));

onMounted(() => {
  if (!appStore.systemStatus) {
    void appStore.loadSystemStatus();
  }
});
</script>
