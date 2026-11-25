<template>
  <div class="app">
    <header>
      <strong>RedResidencias UPCH</strong>
      <span v-if="user">{{ user.username }} ({{ user.rol }})</span>
      <button @click="logout">Salir</button>
    </header>
    <nav>
      <button v-for="t in tabs" :key="t" @click="tab = t" :class="{ active: tab === t }">{{ t }}</button>
    </nav>
    <main>
      <Students v-if="tab === 'Estudiantes'" />
      <Projects v-if="tab === 'Proyectos'" />
      <Assignments v-if="tab === 'Asignaciones'" />
      <Expedientes v-if="tab === 'Expedientes'" />
      <Recommendations v-if="tab === 'Recomendación'" />
      <Outbox v-if="tab === 'Outbox'" />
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
import { Auth } from "../api";

const tabs = ["Estudiantes", "Proyectos", "Asignaciones", "Expedientes", "Recomendación", "Outbox"];
const tab = ref("Estudiantes");
const user = ref<any>(JSON.parse(localStorage.getItem("user") || "null"));
const router = useRouter();

function logout() {
  Auth.logout().finally(() => {
    localStorage.removeItem("csrf_token");
    localStorage.removeItem("user");
    router.push("/login");
  });
}
</script>

<style>
.app { font-family: system-ui; }
header { display: flex; gap: 16px; align-items: center; padding: 12px 16px; background: #1f3864; color: #fff; }
header button { margin-left: auto; }
nav { display: flex; gap: 4px; padding: 8px; background: #eef; }
nav button { padding: 6px 12px; border: 1px solid #ccc; background: #fff; cursor: pointer; }
nav button.active { background: #1f3864; color: #fff; }
main { padding: 16px; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #ddd; padding: 6px; text-align: left; }
input, select { padding: 6px; margin: 4px; }
button.primary { background: #1f3864; color: #fff; border: none; padding: 6px 12px; cursor: pointer; }
.err { color: #b00; }
</style>
