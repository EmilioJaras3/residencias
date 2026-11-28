<template>
  <div>
    <h2>Expedientes</h2>
    <input v-model="aid" placeholder="ID de asignación" style="width: 420px" />
    <button class="primary" @click="load">Cargar</button>
    <p class="err" role="alert" v-if="error">{{ error }}</p>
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
      <div v-if="canAddReport">
        <h3>Agregar reporte</h3>
        <input v-model="rep.periodo" type="month" aria-label="Periodo del reporte" />
        <input v-model="rep.contenido.resumen" placeholder="resumen" />
        <button class="primary" @click="addReporte" :disabled="!rep.periodo || !rep.contenido.resumen">Agregar</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { api, ApiError } from "../api";

const aid = ref("10000000-0000-4000-8000-000000000701");
const doc = ref<any>(null);
const error = ref("");
const rep = ref({ periodo: "", contenido: { resumen: "" } });
const user = JSON.parse(localStorage.getItem("user") || "null");
const canAddReport = user?.rol === "ASESOR";

async function load() {
  error.value = "";
  doc.value = null;
  try { doc.value = await api(`/expedientes/${encodeURIComponent(aid.value)}`); }
  catch (e: any) {
    error.value = e instanceof ApiError && e.status === 503 ? "La base documental no está disponible." : e.message;
  }
}
async function addReporte() {
  error.value = "";
  try {
    const body = { ...rep.value, id_reporte: crypto.randomUUID(), evaluaciones: [] };
    doc.value = await api(`/expedientes/${encodeURIComponent(aid.value)}/reportes`, { method: "POST", body: JSON.stringify(body) });
    rep.value.contenido.resumen = "";
  } catch (e: any) { error.value = e.message; }
}
</script>
