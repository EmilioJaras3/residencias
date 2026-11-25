<template>
  <div class="login-wrap">
    <div class="glass login-card">
      <div class="logo">RR</div>
      <h1>RedResidencias UPCH</h1>
      <p class="hint">Gestión de residencias profesionales y servicio social</p>
      <form @submit.prevent="submit">
        <input v-model="username" placeholder="usuario" />
        <input v-model="password" type="password" placeholder="contraseña" />
        <button class="btn" :disabled="loading">{{ loading ? 'Entrando…' : 'Entrar' }}</button>
        <p class="err" v-if="error">{{ error }}</p>
      </form>
      <p class="hint demo">Demo: coordinacion@redresidencias.upch / RedResidencias2026!</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import { Auth } from "../api";

const username = ref("coordinacion@redresidencias.upch");
const password = ref("RedResidencias2026!");
const error = ref("");
const loading = ref(false);
const router = useRouter();

async function submit() {
  error.value = ""; loading.value = true;
  try {
    const r: any = await Auth.login(username.value, password.value);
    localStorage.setItem("csrf_token", r.csrf_token);
    localStorage.setItem("user", JSON.stringify(r.user));
    router.push("/app");
  } catch (e: any) {
    error.value = e.message;
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.login-wrap { min-height: 100vh; display: grid; place-items: center; padding: 24px; }
.login-card { max-width: 400px; width: 100%; padding: 32px; text-align: center; }
.logo {
  width: 56px; height: 56px; border-radius: 16px; margin: 0 auto 12px;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #070b1a; font-weight: 800; font-size: 20px; display: grid; place-items: center;
}
h1 { margin: 8px 0 4px; font-size: 20px; }
input { display: block; width: 100%; margin: 10px 0; }
button { width: 100%; margin-top: 8px; }
.demo { margin-top: 16px; font-size: 11px; }
</style>
