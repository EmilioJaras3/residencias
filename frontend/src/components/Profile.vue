<template>
  <section class="profile" aria-labelledby="profile-title">
    <div class="heading">
      <div>
        <h2 id="profile-title">Mi perfil</h2>
        <p>Tu información y actividad, consultadas en las bases del sistema.</p>
      </div>
      <button class="primary" type="button" :disabled="loading" @click="load">
        {{ loading ? "Actualizando…" : "Actualizar perfil" }}
      </button>
    </div>

    <p v-if="loading" role="status" aria-live="polite">Consultando tu perfil…</p>
    <p v-if="error" class="err" role="alert">{{ error }}</p>
    <p v-if="profile?.operation_status === 'partial'" class="notice" role="status" aria-live="polite">
      La consulta se completó parcialmente. Se conserva la última información visible de las fuentes no disponibles.
    </p>

    <div v-if="profile" class="sources">
      <section class="source-card" aria-labelledby="postgres-title">
        <h3 id="postgres-title">Datos académicos <span class="source-status">{{ profileSourceLabel(profile.postgresql?.status) }}</span></h3>
        <template v-if="academic">
          <div v-if="academic.student" class="block">
            <h4>Mi ficha</h4>
            <dl>
              <template v-if="academic.student.nombre"><dt>Nombre</dt><dd>{{ academic.student.nombre }}</dd></template>
              <template v-if="academic.student.matricula"><dt>Matrícula</dt><dd>{{ academic.student.matricula }}</dd></template>
              <template v-if="academic.student.estado"><dt>Estado</dt><dd>{{ academic.student.estado }}</dd></template>
            </dl>
          </div>
          <div v-if="academic.assignment" class="block">
            <h4>Asignación activa</h4>
            <dl>
              <template v-if="academic.project?.nombre || academic.assignment.proyecto?.nombre"><dt>Proyecto</dt><dd>{{ academic.project?.nombre || academic.assignment.proyecto?.nombre }}</dd></template>
              <template v-if="academic.assignment.estado"><dt>Estado</dt><dd>{{ academic.assignment.estado }}</dd></template>
              <template v-if="academic.assignment.fecha_asignacion"><dt>Fecha</dt><dd>{{ academic.assignment.fecha_asignacion }}</dd></template>
            </dl>
          </div>
          <p v-if="!academic.student && !academic.assignment">No hay ficha o asignación para mostrar.</p>
        </template>
        <p v-else-if="profile.postgresql?.status === 'absent_confirmed'">No hay datos académicos registrados.</p>
      </section>

      <section class="source-card" aria-labelledby="mongodb-title">
        <h3 id="mongodb-title">Expediente <span class="source-status">{{ profileSourceLabel(profile.mongodb?.status) }}</span></h3>
        <template v-if="expediente">
          <div v-if="expediente.reportes?.length">
            <article v-for="(report, index) in expediente.reportes" :key="report.periodo || index" class="report">
              <h4>Reporte{{ report.periodo ? ` · ${report.periodo}` : "" }}</h4>
              <p v-if="report.contenido?.resumen">{{ report.contenido.resumen }}</p>
            </article>
          </div>
          <p v-else>No hay reportes en tu expediente.</p>
        </template>
        <p v-else-if="profile.mongodb?.status === 'absent_confirmed'">No hay expediente registrado.</p>
      </section>

      <section class="source-card" aria-labelledby="neo4j-title">
        <h3 id="neo4j-title">Recomendaciones y compañeros <span class="source-status">{{ profileSourceLabel(profile.neo4j?.status) }}</span></h3>
        <template v-if="network">
          <div class="block">
            <h4>Proyectos recomendados</h4>
            <ul v-if="network.recommendations?.length">
              <li v-for="(recommendation, index) in network.recommendations" :key="recommendation.proyecto_id || index">
                <strong>{{ recommendation.nombre }}</strong>
                <span v-if="recommendation.coincidencias != null"> · {{ recommendation.coincidencias }} coincidencias</span>
                <span v-if="recommendation.competencias?.length"> — {{ recommendation.competencias.join(", ") }}</span>
              </li>
            </ul>
            <p v-else-if="profile.neo4j?.status === 'available'">No hay proyectos recomendados por ahora.</p>
          </div>
          <div class="block">
            <h4>Compañeros afines</h4>
            <ul v-if="visiblePeers.length">
              <li v-for="(peer, index) in visiblePeers" :key="`${peer.nombre}-${index}`">
                <strong>{{ peer.nombre }}</strong>
                <span v-if="peer.competencias.length"> · Competencias compartidas: {{ peer.competencias.join(", ") }}</span>
                <span v-else> · Sin competencias compartidas registradas</span>
              </li>
            </ul>
            <p v-else-if="profile.neo4j?.status === 'available'">No hay compañeros para mostrar.</p>
          </div>
        </template>
        <p v-else-if="profile.neo4j?.status === 'absent_confirmed'">No hay recomendaciones o compañeros para mostrar.</p>
      </section>
    </div>
    <p v-else-if="!loading" role="status">Todavía no hay información para mostrar. Podés volver a intentar.</p>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { loadProfile, mergeProfile, profileSourceLabel, visiblePeer, type StudentProfile } from "../profile";

const profile = ref<StudentProfile | null>(null);
const loading = ref(false);
const error = ref("");
const academic = computed(() => profile.value?.postgresql?.data);
const expediente = computed(() => profile.value?.mongodb?.data);
const network = computed(() => profile.value?.neo4j?.data);
const visiblePeers = computed(() => (profile.value?.neo4j?.data?.peers ?? []).map(visiblePeer));

async function load() {
  if (loading.value) return;
  loading.value = true;
  error.value = "";
  try {
    profile.value = mergeProfile(profile.value, await loadProfile());
  } catch {
    error.value = "No se pudo actualizar el perfil. La información que ya estaba visible se conserva.";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<style scoped>
.profile { display: flex; flex-direction: column; gap: 16px; }
.heading { display: flex; align-items: center; justify-content: space-between; gap: 16px; }
.heading h2, .heading p { margin: 0 0 6px; }
.heading p, .source-status { color: var(--muted); font-size: 13px; }
.sources { display: grid; gap: 16px; }
.source-card { border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
.source-card h3 { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin: 0 0 12px; }
.source-card h4 { margin: 8px 0; }
.block + .block, .report + .report { margin-top: 14px; }
.report { border-top: 1px solid var(--border); padding-top: 8px; }
dl { display: grid; grid-template-columns: max-content 1fr; gap: 6px 12px; margin: 0; }
dt { color: var(--muted); }
dd { margin: 0; }
ul { padding-left: 20px; margin-bottom: 0; }
.notice { color: var(--muted); }
@media (max-width: 620px) {
  .heading, .source-card h3 { align-items: flex-start; flex-direction: column; }
}
</style>
