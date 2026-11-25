<template>
  <div>
    <h2>Asignaciones</h2>
    <div v-if="isCoordOrAdvisor">
      <select v-model="form.estudiante_id"><option v-for="s in students" :value="s.id">{{ s.matricula }} - {{ s.nombre }}</option></select>
      <select v-model="form.proyecto_id"><option v-for="p in projects" :value="p.id">{{ p.nombre }}</option></select>
      <select v-model="form.asesor_academico_id"><option v-for="a in advisors.filter(x=>x.tipo_asesor==='ACADEMICO')" :value="a.id">{{ a.nombre }}</option></select>
      <select v-model="form.asesor_empresa_id"><option v-for="a in advisors.filter(x=>x.tipo_asesor==='EMPRESARIAL')" :value="a.id">{{ a.nombre }}</option></select>
      <button class="primary" @click="create">Asignar</button>
      <p class="err" v-if="error">{{ error }}</p>
    </div>
    <table>
      <thead><tr><th>Estudiante</th><th>Proyecto</th><th>Estado</th><th>Fecha</th></tr></thead>
      <tbody>
        <tr v-for="a in assignments" :key="a.id">
          <td>{{ a.estudiante_id }}</td><td>{{ a.proyecto_id }}</td><td>{{ a.estado }}</td><td>{{ a.fecha_asignacion }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { api } from "../api";

const assignments = ref<any[]>([]);
const students = ref<any[]>([]);
const projects = ref<any[]>([]);
const advisors = ref<any[]>([]);
const form = ref({ estudiante_id: "", proyecto_id: "", asesor_academico_id: "", asesor_empresa_id: "" });
const error = ref("");
const user = JSON.parse(localStorage.getItem("user") || "null");
const isCoordOrAdvisor = computed(() => user?.rol === "COORDINACION" || user?.rol === "ASESOR");

async function load() {
  assignments.value = await api("/assignments");
  students.value = await api("/students");
  projects.value = await api("/projects");
  advisors.value = await api("/advisors");
}
async function create() {
  error.value = "";
  try {
    await api("/assignments", { method: "POST", body: JSON.stringify(form.value) });
    await load();
  } catch (e: any) { error.value = e.message; }
}
onMounted(load);
</script>
