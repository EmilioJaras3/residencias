<template>
  <div>
    <h2>Outbox, diff y reconciliación</h2>
    <button class="primary" @click="run">Ejecutar despachador</button>
    <button class="primary" @click="diff">Calcular diff</button>
    <button class="primary" @click="reconcile">Reconciliar</button>
    <pre v-if="result">{{ JSON.stringify(result, null, 2) }}</pre>
    <p class="err" v-if="error">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { api } from "../api";

const result = ref<any>(null);
const error = ref("");

async function run() { try { result.value = await api("/outbox/run", { method: "POST" }); } catch (e: any) { error.value = e.message; } }
async function diff() { try { result.value = await api("/outbox/diff"); } catch (e: any) { error.value = e.message; } }
async function reconcile() { try { result.value = await api("/outbox/reconcile", { method: "POST" }); } catch (e: any) { error.value = e.message; } }
</script>
