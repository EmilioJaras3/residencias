<template>
  <div>
    <h2>Proyectos</h2>
    <div v-if="isCoord">
      <input v-model="form.nombre" placeholder="nombre" />
      <select v-model="form.modalidad"><option>RESIDENCIA</option><option>SERVICIO_SOCIAL</option></select>
      <input v-model.number="form.cupo" type="number" placeholder="cupo" />
      <select v-model="form.empresa_id">
        <option value="10000000-0000-4000-8000-000000000401">Empresa Horizonte</option>
        <option value="10000000-0000-4000-8000-000000000402">Empresa Andina</option>
      </select>
      <select v-model="form.estado"><option>ABIERTO</option><option>CERRADO</option></select>
      <button class="primary" @click="create">Crear</button>
      <p class="err" v-if="error">{{ error }}</p>
    </div>
    <table>
      <thead><tr><th>Nombre</th><th>Modalidad</th><th>Cupo</th><th>Disponible</th><th>Estado</th></tr></thead>
      <tbody>
        <tr v-for="p in projects" :key="p.id">
          <td>{{ p.nombre }}</td><td>{{ p.modalidad }}</td><td>{{ p.cupo }}</td>
          <td>{{ cupo[p.id] ?? '-' }}</td><td>{{ p.estado }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { api } from "../api";

const projects = ref<any[]>([]);
const cupo = ref<Record<string, number>>({});
const form = ref({ nombre: "", modalidad: "RESIDENCIA", cupo: 1, empresa_id: "10000000-0000-4000-8000-000000000401", estado: "ABIERTO" });
const error = ref("");
const user = JSON.parse(localStorage.getItem("user") || "null");
const isCoord = computed(() => user?.rol === "COORDINACION");

async function load() {
  projects.value = await api("/projects");
  for (const p of projects.value) {
    try { const c = await api(`/projects/${p.id}/cupo`); cupo.value[p.id] = c.disponible; } catch {}
  }
}
async function create() {
  error.value = "";
  try {
    await api("/projects", { method: "POST", body: JSON.stringify(form.value) });
    form.value.nombre = "";
    await load();
  } catch (e: any) { error.value = e.message; }
}
onMounted(load);
</script>
