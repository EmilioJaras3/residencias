<template>
  <div>
    <h2>Recomendación y ruta de contacto</h2>
    <label>Estudiante ID <input v-model="sid" style="width:420px" /></label>
    <button class="primary" @click="loadRecs">Recomendar</button>
    <table v-if="recs.length">
      <thead><tr><th>Proyecto</th><th>Coincidencias</th><th>Competencias</th></tr></thead>
      <tbody>
        <tr v-for="r in recs" :key="r.proyecto_id"><td>{{ r.proyecto_id }}</td><td>{{ r.coincidencias }}</td><td>{{ r.competencias.join(', ') }}</td></tr>
      </tbody>
    </table>
    <h3>Ruta de contacto</h3>
    <label>Empresa ID <input v-model="cid" style="width:420px" /></label>
    <button class="primary" @click="loadRoute">Calcular ruta</button>
    <p v-if="route">Nodos: {{ route.nodos.join(' → ') }} (saltos: {{ route.saltos }})</p>
    <p class="err" v-if="error">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { api } from "../api";

const sid = ref("10000000-0000-4000-8000-000000000202");
const cid = ref("10000000-0000-4000-8000-000000000402");
const recs = ref<any[]>([]);
const route = ref<any>(null);
const error = ref("");

async function loadRecs() {
  error.value = "";
  try { recs.value = await api(`/graph/recommendations/${sid.value}`); }
  catch (e: any) { error.value = e.message; }
}
async function loadRoute() {
  error.value = "";
  try { route.value = await api(`/graph/contact-route?student_id=${sid.value}&company_id=${cid.value}`); }
  catch (e: any) { error.value = e.message; }
}
</script>
