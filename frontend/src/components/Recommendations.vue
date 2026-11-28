<template>
  <div>
    <h2>Recomendación y ruta de contacto</h2>
    <label>Estudiante ID <input :value="sid" style="width:420px" readonly /></label>
    <button class="primary" @click="loadRecs">Recomendar</button>
    <table v-if="recs.length">
      <thead><tr><th>Proyecto</th><th>Coincidencias</th><th>Competencias</th></tr></thead>
      <tbody>
        <tr v-for="r in recs" :key="r.proyecto_id"><td>{{ r.proyecto?.nombre ?? r.proyecto_id }}</td><td>{{ r.coincidencias }}</td><td>{{ r.competencias.join(', ') }}</td></tr>
      </tbody>
    </table>
    <p v-if="searchedRecs && !recs.length" role="status">No hay proyectos coincidentes.</p>
    <p class="err" role="alert" v-if="recommendationError">{{ recommendationError }}</p>
    <h3>Ruta de contacto</h3>
    <label>Empresa ID <input v-model="cid" style="width:420px" /></label>
    <button class="primary" @click="loadRoute">Calcular ruta</button>
    <p v-if="route?.nodos?.length">Nodos: {{ route.nodos.join(' → ') }} (saltos: {{ route.saltos }})</p>
    <p v-else-if="searchedRoute" role="status">No hay una ruta de contacto.</p>
    <p class="err" role="alert" v-if="routeError">{{ routeError }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { api, ApiError } from "../api";

const user = JSON.parse(localStorage.getItem("user") || "null");
const sid = user?.estudiante_id ?? "";
const cid = ref("10000000-0000-4000-8000-000000000402");
const recs = ref<any[]>([]);
const route = ref<any>(null);
const recommendationError = ref("");
const routeError = ref("");
const searchedRecs = ref(false);
const searchedRoute = ref(false);

async function loadRecs() {
  recommendationError.value = "";
  searchedRecs.value = false;
  recs.value = [];
  try {
    recs.value = await api(`/graph/recommendations/${encodeURIComponent(sid)}`);
    searchedRecs.value = true;
  } catch (e: any) {
    recommendationError.value = e instanceof ApiError && e.status === 503
      ? "Las recomendaciones no están disponibles en este momento." : e.message;
  }
}
async function loadRoute() {
  routeError.value = "";
  searchedRoute.value = false;
  route.value = null;
  try {
    const query = new URLSearchParams({ student_id: sid, company_id: cid.value });
    route.value = await api(`/graph/contact-route?${query}`);
    searchedRoute.value = true;
  } catch (e: any) {
    routeError.value = e instanceof ApiError && e.status === 503
      ? "La ruta de contacto no está disponible en este momento." : e.message;
  }
}
</script>
