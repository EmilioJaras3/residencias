<template>
  <div>
    <h2>Estudiantes</h2>
    <p v-if="loading" class="hint">Cargando…</p>
    <p class="err" v-if="error">{{ error }}</p>
    <div v-if="isCoord">
      <input v-model="form.matricula" placeholder="matrícula" :disabled="saving" />
      <input v-model="form.nombre" placeholder="nombre" :disabled="saving" />
      <select v-model="form.carrera_id" :disabled="saving">
        <option value="10000000-0000-4000-8000-000000000101">Ingeniería Ambiental</option>
        <option value="10000000-0000-4000-8000-000000000102">Ingeniería de Sistemas</option>
      </select>
      <select v-model="form.estado" :disabled="saving"><option>ACTIVO</option><option>EGRESADO</option></select>
      <button class="primary" @click="create" :disabled="saving || !form.matricula || !form.nombre">{{ saving ? 'Guardando…' : 'Crear' }}</button>
    </div>
    <table v-if="students.length">
      <thead><tr><th>Matrícula</th><th>Nombre</th><th>Estado</th><th v-if="isCoord">Acciones</th></tr></thead>
      <tbody>
        <tr v-for="s in students" :key="s.id">
          <td>{{ s.matricula }}</td><td>{{ s.nombre }}</td><td>{{ s.estado }}</td>
          <td v-if="isCoord"><button @click="remove(s.id)" :disabled="saving">Eliminar</button></td>
        </tr>
      </tbody>
    </table>
    <p v-else-if="!loading" class="hint">Sin estudiantes.</p>
    <div class="pagination" v-if="students.length || offset > 0">
      <button @click="prevPage" :disabled="offset === 0 || loading">← Anterior</button>
      <span>Página {{ Math.floor(offset / pageSize) + 1 }}</span>
      <button @click="nextPage" :disabled="students.length < pageSize || loading">Siguiente →</button>
      <select v-model="pageSize" @change="load" style="width: auto; margin-left: 8px;">
        <option :value="5">5 por página</option>
        <option :value="10">10 por página</option>
        <option :value="20">20 por página</option>
      </select>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { api } from "../api";

const students = ref<any[]>([]);
const form = ref({ matricula: "", nombre: "", carrera_id: "10000000-0000-4000-8000-000000000101", estado: "ACTIVO" });
const error = ref("");
const loading = ref(false);
const saving = ref(false);
const offset = ref(0);
const pageSize = ref(10);
const user = JSON.parse(localStorage.getItem("user") || "null");
const isCoord = computed(() => user?.rol === "COORDINACION");

async function load() {
  loading.value = true; error.value = "";
  try { students.value = await api(`/students?limit=${pageSize.value}&offset=${offset.value}`); }
  catch (e: any) { error.value = e.message; }
  finally { loading.value = false; }
}
function nextPage() { offset.value += pageSize.value; load(); }
function prevPage() { offset.value = Math.max(0, offset.value - pageSize.value); load(); }
async function create() {
  error.value = ""; saving.value = true;
  try {
    await api("/students", { method: "POST", body: JSON.stringify(form.value) });
    form.value.matricula = ""; form.value.nombre = "";
    offset.value = 0;
    await load();
  } catch (e: any) { error.value = e.message; }
  finally { saving.value = false; }
}
async function remove(id: string) {
  if (!confirm("¿Eliminar estudiante?")) return;
  error.value = ""; saving.value = true;
  try {
    await api(`/students/${id}`, { method: "DELETE" });
    await load();
  } catch (e: any) { error.value = e.message; }
  finally { saving.value = false; }
}
onMounted(load);
</script>
