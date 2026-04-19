import { createApp } from "vue";
import App from "@/App.vue";
import router from "@/router";
import { pinia } from "@/stores";
import { useAuthStore } from "@/stores/auth";
import "@/styles/tokens.css";
import "@/styles/global.css";

const app = createApp(App);

app.use(pinia);

const authStore = useAuthStore(pinia);
authStore.restore();

app.use(router);
app.mount("#app");
