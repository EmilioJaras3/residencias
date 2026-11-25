import { createRouter, createWebHistory } from "vue-router";
import Login from "../views/Login.vue";
import Landing from "../views/Landing.vue";
import Dashboard from "../views/Dashboard.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/login", component: Login },
    { path: "/", component: Landing },
    { path: "/app", component: Dashboard, meta: { requiresAuth: true } },
  ],
});

router.beforeEach((to) => {
  const token = localStorage.getItem("csrf_token");
  if (to.meta.requiresAuth && !token) return "/login";
  return true;
});

export default router;
