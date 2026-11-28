<template>
  <div>
    <h2>Asignaciones</h2>
    <p class="err" v-if="error">{{ error }}</p>
    <p v-if="notice" role="status">{{ notice }}</p>
    <div v-if="isCoordinator">
      <select v-model="form.estudiante_id"><option v-for="s in students" :value="s.id">{{ s.matricula }} - {{ s.nombre }}</option></select>
      <select v-model="form.proyecto_id"><option v-for="p in projects" :value="p.id">{{ p.nombre }}</option></select>
      <select v-model="form.asesor_academico_id"><option v-for="a in advisors.filter(x=>x.tipo_asesor==='ACADEMICO')" :value="a.id">{{ a.nombre }}</option></select>
      <select v-model="form.asesor_empresa_id"><option value="">Sin asesor empresarial</option><option v-for="a in advisors.filter(x=>x.tipo_asesor==='EMPRESARIAL')" :value="a.id">{{ a.nombre }}</option></select>
      <button class="primary" @click="create" :disabled="saving || !form.estudiante_id || !form.proyecto_id || !form.asesor_academico_id">Asignar</button>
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
import { ref, onMounted } from "vue";
import { api, projectionNotice } from "../api";

const assignments = ref<any[]>([]);
const students = ref<any[]>([]);
const projects = ref<any[]>([]);
const advisors = ref<any[]>([]);
const form = ref({ estudiante_id: "", proyecto_id: "", asesor_academico_id: "", asesor_empresa_id: "" });
const error = ref("");
const notice = ref("");
const saving = ref(false);
const user = JSON.parse(localStorage.getItem("user") || "null");
const isCoordinator = user?.rol === "COORDINACION";

async function load() {
  try {
    assignments.value = await api("/assignments");
    if (isCoordinator) {
      [students.value, projects.value, advisors.value] = await Promise.all([
        api("/students"), api("/projects"), api("/advisors"),
      ]);
    }
  } catch (e: any) { error.value = e.message; }
}
async function create() {
  error.value = ""; notice.value = ""; saving.value = true;
  try {
    const body = { ...form.value, asesor_empresa_id: form.value.asesor_empresa_id || null };
    notice.value = projectionNotice(await api("/assignments", { method: "POST", body: JSON.stringify(body) }));
    await load();
  } catch (e: any) { error.value = e.message; }
  finally { saving.value = false; }
}
onMounted(load);
</script>
