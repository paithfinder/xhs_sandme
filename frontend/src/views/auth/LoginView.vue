<template>
  <div class="min-h-screen px-4 py-6 md:px-6 lg:px-8">
    <div class="mx-auto grid min-h-[calc(100vh-3rem)] max-w-[1280px] overflow-hidden rounded-[32px] border border-line bg-surface shadow-panel lg:grid-cols-[1.1fr_0.9fr]">
      <section class="relative overflow-hidden bg-[linear-gradient(135deg,#f6e5da_0%,#f3efe7_45%,#e2ece8_100%)] p-8 md:p-10">
        <div class="absolute left-[-40px] top-10 h-40 w-40 rounded-full bg-[rgba(212,92,74,0.16)]" />
        <div class="absolute bottom-8 right-10 h-52 w-52 rounded-[42px] bg-[rgba(47,107,102,0.14)]" />
        <div class="relative flex h-full flex-col justify-between">
          <div>
            <BaseTag tone="secondary">Beauty Insight Console</BaseTag>
            <h1 class="page-title mt-6 max-w-[520px] text-4xl font-semibold leading-tight text-text-main md:text-5xl">
              小红书美妆分析平台
            </h1>
            <p class="mt-5 max-w-[520px] text-base leading-8 text-text-sub">
              围绕妆容趋势、品牌热度、用户口碑与样本证据，构建一套适合展示、答辩与继续扩展的数据分析平台。
            </p>
          </div>

          <div class="mt-10 grid gap-4 md:grid-cols-3">
            <div class="rounded-card border border-[rgba(255,255,255,0.45)] bg-[rgba(255,255,255,0.52)] px-4 py-4">
              <p class="text-sm font-semibold text-text-main">热度分析</p>
              <p class="mt-2 text-sm leading-6 text-text-sub">品牌、产品与互动表现一屏把握。</p>
            </div>
            <div class="rounded-card border border-[rgba(255,255,255,0.45)] bg-[rgba(255,255,255,0.52)] px-4 py-4">
              <p class="text-sm font-semibold text-text-main">情感洞察</p>
              <p class="mt-2 text-sm leading-6 text-text-sub">查看正负面样本和口碑结构。</p>
            </div>
            <div class="rounded-card border border-[rgba(255,255,255,0.45)] bg-[rgba(255,255,255,0.52)] px-4 py-4">
              <p class="text-sm font-semibold text-text-main">趋势发现</p>
              <p class="mt-2 text-sm leading-6 text-text-sub">主题演化、OCR 增强与代表样本联动展示。</p>
            </div>
          </div>
        </div>
      </section>

      <section class="flex items-center justify-center px-6 py-8 md:px-10">
        <div class="w-full max-w-[420px]">
          <div class="rounded-panel border border-line bg-[#fffaf5] p-7 shadow-card">
            <p class="text-sm uppercase tracking-[0.18em] text-text-sub">Welcome Back</p>
            <h2 class="mt-3 text-3xl font-semibold text-text-main">欢迎登录</h2>
            <p class="mt-3 text-sm leading-7 text-text-sub">
              默认开发账号可使用 `.env` 中配置的管理员账户。首次开发阶段，后端缺省账号为 `admin`。
            </p>

            <form class="mt-8 space-y-5" @submit.prevent="handleSubmit">
              <BaseInput
                v-model="form.username"
                label="账号"
                autocomplete="username"
                placeholder="请输入管理员账号"
                :error="errors.username"
              />
              <BaseInput
                v-model="form.password"
                label="密码"
                type="password"
                autocomplete="current-password"
                placeholder="请输入登录密码"
                :error="errors.password"
              />

              <p v-if="submitError" class="rounded-btn border border-[rgba(197,75,75,0.2)] bg-[rgba(197,75,75,0.08)] px-4 py-3 text-sm text-danger">
                {{ submitError }}
              </p>

              <BaseButton class="w-full" type="submit" :disabled="authStore.loading">
                {{ authStore.loading ? "登录中..." : "进入平台" }}
              </BaseButton>
            </form>

            <p class="mt-6 text-xs leading-6 text-text-sub">
              当前版本采用轻量认证方案，登录成功后将进入分析首页并持久化本地令牌。
            </p>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import BaseButton from "@/components/base/BaseButton.vue";
import BaseInput from "@/components/base/BaseInput.vue";
import BaseTag from "@/components/base/BaseTag.vue";
import { useAuthStore } from "@/stores/auth";

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();

const form = reactive({
  username: "admin",
  password: "admin123",
});

const errors = reactive({
  username: "",
  password: "",
});

const submitError = ref("");

async function handleSubmit() {
  errors.username = form.username ? "" : "请输入账号";
  errors.password = form.password ? "" : "请输入密码";
  submitError.value = "";
  if (errors.username || errors.password) return;

  try {
    await authStore.login({ ...form });
    const redirectTarget = typeof route.query.redirect === "string" ? route.query.redirect : "/dashboard";
    await router.push(redirectTarget);
  } catch (error) {
    submitError.value = "登录失败，请检查账号密码或后端服务状态。";
  }
}
</script>
