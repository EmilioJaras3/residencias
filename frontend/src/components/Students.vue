<template>
  <div>
    <h2>Estudiantes</h2>
    <div v-if="isCoord">
      <input v-model="form.matricula" placeholder="matrícula" />
      <input v-model="form.nombre" placeholder="nombre" />
      <select v-model="form.carrera_id">
        <option value="10000000-0000-4000-8000-000000000101">Ingeniería Ambiental</option>
        <option value="10000000-0000-4000-8000-000000000102">Ingeniería de Sistemas</option>
      </select>
      <select v-model="form.estado"><option>ACTIVO</option><option>EGRESADO</option></select>
      <button class="primary" @click="create">Crear</button>
      <p class="err" v-if="error">{{ error }}</p>
    </div>
    <table>
      <thead><tr><th>Matrícula</th><th>Nombre</th><th>Estado</th></tr></thead>
      <tbody>
        <tr v-for="s in students" :key="s.id"><td>{{ s.matricula }}</td><td>{{ s.nombre }}</td><td>{{ s.estado }}</td></tr>
      </tbody>
    </table>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { api } from "../api";

const students = ref<any[]>([]);
const form = ref({ matricula: "", nombre: "", carrera_id: "10000000-0000-4000-8000-000000000101", estado: "ACTIVO" });
const error = ref("");
const user = JSON.parse(localStorage.getItem("user") || "null");
const isCoord = computed(() => user?.rol === "COORDINACION");

async function load() { students.value = await api("/students"); }
async function create() {
  error.value = "";
  try {
    await api("/students", { method: "POST", body: JSON.stringify(form.value) });
    form.value.matricula = ""; form.value.nombre = "";
    await load();
  } catch (e: any) { error.value = e.message; }
}
onMounted(load);
</script>
