<template>
  <div class="shell">
    <header class="glass topbar">
      <div class="brand">
        <span class="logo">RR</span>
        <div>
          <div class="brand-title">RedResidencias UPCH</div>
          <div class="brand-sub">Gestión de residencias y servicio social</div>
        </div>
      </div>
      <div class="user">
        <span v-if="user">{{ user.username }} · {{ user.rol }}</span>
        <button class="btn" @click="logout">Salir</button>
      </div>
    </header>
    <nav class="glass tabs">
      <button v-for="t in tabs" :key="t" @click="tab = t" :class="{ active: tab === t }">{{ t }}</button>
    </nav>
    <main class="content glass">
      <Students v-if="tab === 'Estudiantes'" />
      <Projects v-if="tab === 'Proyectos'" />
      <Assignments v-if="tab === 'Asignaciones'" />
      <Expedientes v-if="tab === 'Expedientes'" />
      <Recommendations v-if="tab === 'Recomendación'" />
      <Outbox v-if="tab === 'Outbox'" />
      <Profile v-if="tab === 'Mi perfil' && user?.rol === 'ESTUDIANTE'" />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import Students from "../components/Students.vue";
import Projects from "../components/Projects.vue";
import Assignments from "../components/Assignments.vue";
import Expedientes from "../components/Expedientes.vue";
import Recommendations from "../components/Recommendations.vue";
import Outbox from "../components/Outbox.vue";
import Profile from "../components/Profile.vue";
import { Auth } from "../api";

const user = ref<any>(JSON.parse(localStorage.getItem("user") || "null"));
const roleTabs: Record<string, string[]> = {
  COORDINACION: ["Estudiantes", "Proyectos", "Asignaciones", "Outbox"],
  ASESOR: ["Asignaciones", "Expedientes"],
  ESTUDIANTE: ["Asignaciones", "Expedientes", "Recomendación", "Mi perfil"],
};
const tabs = roleTabs[user.value?.rol] || [];
const tab = ref(tabs[0]);
const router = useRouter();

function logout() {
  Auth.logout().finally(() => {
    localStorage.removeItem("csrf_token");
    localStorage.removeItem("user");
    router.push("/login");
  });
}
</script>

<style scoped>
.shell { max-width: 1180px; margin: 24px auto; padding: 0 16px; display: flex; flex-direction: column; gap: 16px; }
.topbar { position: sticky; top: 12px; z-index: 10; display: flex; align-items: center; justify-content: space-between; padding: 14px 20px; }
.brand { display: flex; align-items: center; gap: 12px; }
.logo {
  width: 40px; height: 40px; border-radius: 12px;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #070b1a; font-weight: 800; display: grid; place-items: center;
}
.brand-title { font-weight: 700; font-size: 16px; }
.brand-sub { color: var(--muted); font-size: 12px; }
.user { display: flex; align-items: center; gap: 12px; color: var(--muted); font-size: 13px; }
.tabs { display: flex; gap: 6px; padding: 8px; overflow-x: auto; }
.tabs button {
  padding: 8px 14px; border: 1px solid var(--border); background: transparent;
  color: var(--text); border-radius: 10px; cursor: pointer; white-space: nowrap;
  transition: background .15s;
}
.tabs button.active { background: linear-gradient(135deg, var(--accent), var(--accent-2)); color: #070b1a; border-color: transparent; }
.content { padding: 20px; min-height: 400px; }
</style>
