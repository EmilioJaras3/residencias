<template>
  <div>
    <h2>Expedientes</h2>
    <input v-model="aid" placeholder="ID de asignación" style="width: 420px" />
    <button class="primary" @click="load">Cargar</button>
    <div v-if="doc">
      <h3>Reportes</h3>
      <div v-for="r in doc.reportes" :key="r.id_reporte" style="border:1px solid #ddd;padding:8px;margin:8px 0">
        <strong>{{ r.id_reporte }}</strong> ({{ r.periodo }})
        <p>{{ r.contenido?.resumen }}</p>
        <div v-for="ev in r.evaluaciones" :key="ev.id_evaluacion">
          <em>{{ ev.id_evaluacion }}</em>
          <div v-for="resp in ev.respuestas" :key="resp.codigo_criterio">
            {{ resp.codigo_criterio }}: {{ resp.valor }}
          </div>
        </div>
      </div>
      <h3>Agregar reporte</h3>
      <input v-model="rep.id_reporte" placeholder="id_reporte" />
      <input v-model="rep.periodo" placeholder="periodo YYYY-MM" />
      <input v-model="rep.contenido.resumen" placeholder="resumen" />
      <button class="primary" @click="addReporte">Agregar</button>
      <p class="err" v-if="error">{{ error }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { api } from "../api";

const aid = ref("10000000-0000-4000-8000-000000000701");
const doc = ref<any>(null);
const error = ref("");
const rep = ref({ id_reporte: "rep-ui", periodo: "2026-10", contenido: { resumen: "Reporte UI" } });

async function load() {
  error.value = "";
  try { doc.value = await api(`/expedientes/${aid.value}`); }
  catch (e: any) { error.value = e.message; }
}
async function addReporte() {
  error.value = "";
  try {
    doc.value = await api(`/expedientes/${aid.value}/reportes`, { method: "POST", body: JSON.stringify({ ...rep.value, evaluaciones: [] }) });
  } catch (e: any) { error.value = e.message; }
}
</script>
