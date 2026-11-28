<template>
  <div>
    <h2>Proyectos</h2>
    <p v-if="loading" class="hint">Cargando…</p>
    <p class="err" v-if="error">{{ error }}</p>
    <p v-if="notice" role="status">{{ notice }}</p>
    <div v-if="isCoord">
      <input v-model="form.nombre" placeholder="nombre" :disabled="saving" />
      <select v-model="form.modalidad" :disabled="saving"><option>RESIDENCIA</option><option>SERVICIO_SOCIAL</option></select>
      <input v-model.number="form.cupo" type="number" placeholder="cupo" :disabled="saving" />
      <select v-model="form.empresa_id" :disabled="saving">
        <option value="10000000-0000-4000-8000-000000000401">Empresa Horizonte</option>
        <option value="10000000-0000-4000-8000-000000000402">Empresa Andina</option>
      </select>
      <select v-model="form.estado" :disabled="saving"><option>ABIERTO</option><option>CERRADO</option></select>
      <button class="primary" @click="create" :disabled="saving">{{ saving ? 'Guardando…' : 'Crear' }}</button>
    </div>
    <table v-if="projects.length">
      <thead><tr><th>Nombre</th><th>Modalidad</th><th>Cupo</th><th>Disponible</th><th>Estado</th><th v-if="isCoord">Acciones</th></tr></thead>
      <tbody>
        <tr v-for="p in projects" :key="p.id">
          <td>{{ p.nombre }}</td><td>{{ p.modalidad }}</td><td>{{ p.cupo }}</td>
          <td>{{ cupo[p.id] ?? '-' }}</td><td>{{ p.estado }}</td>
          <td v-if="isCoord"><button @click="remove(p.id)" :disabled="saving">Eliminar</button></td>
        </tr>
      </tbody>
    </table>
    <p v-else-if="!loading" class="hint">Sin proyectos.</p>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { api, projectionNotice } from "../api";

const projects = ref<any[]>([]);
const cupo = ref<Record<string, number>>({});
const form = ref({ nombre: "", modalidad: "RESIDENCIA", cupo: 1, empresa_id: "10000000-0000-4000-8000-000000000401", estado: "ABIERTO" });
const error = ref("");
const notice = ref("");
const loading = ref(false);
const saving = ref(false);
const user = JSON.parse(localStorage.getItem("user") || "null");
const isCoord = computed(() => user?.rol === "COORDINACION");

async function load() {
  loading.value = true; error.value = "";
  try {
    projects.value = await api("/projects");
    for (const p of projects.value) {
      try { const c = await api(`/projects/${p.id}/cupo`); cupo.value[p.id] = c.disponible; } catch {}
    }
  } catch (e: any) { error.value = e.message; }
  finally { loading.value = false; }
}
async function create() {
  error.value = ""; notice.value = ""; saving.value = true;
  try {
    const result = await api("/projects", { method: "POST", body: JSON.stringify(form.value) });
    notice.value = projectionNotice(result);
    form.value.nombre = "";
    await load();
  } catch (e: any) { error.value = e.message; }
  finally { saving.value = false; }
}
async function remove(id: string) {
  if (!confirm("¿Eliminar proyecto?")) return;
  error.value = ""; notice.value = ""; saving.value = true;
  try {
    notice.value = projectionNotice(await api(`/projects/${id}`, { method: "DELETE" }));
    await load();
  } catch (e: any) { error.value = e.message; }
  finally { saving.value = false; }
}
onMounted(load);
</script>
