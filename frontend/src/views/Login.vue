<template>
  <div class="login">
    <h1>RedResidencias UPCH</h1>
    <form @submit.prevent="submit">
      <input v-model="username" placeholder="usuario" />
      <input v-model="password" type="password" placeholder="contraseña" />
      <button>Entrar</button>
      <p class="err" v-if="error">{{ error }}</p>
    </form>
    <p class="hint">Demo: coordinacion@redresidencias.upch / RedResidencias2026!</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import { Auth } from "../api";

const username = ref("coordinacion@redresidencias.upch");
const password = ref("RedResidencias2026!");
const error = ref("");
const router = useRouter();

async function submit() {
  error.value = "";
  try {
    const r: any = await Auth.login(username.value, password.value);
    localStorage.setItem("csrf_token", r.csrf_token);
    localStorage.setItem("user", JSON.stringify(r.user));
    router.push("/");
  } catch (e: any) {
    error.value = e.message;
  }
}
</script>

<style scoped>
.login { max-width: 360px; margin: 80px auto; font-family: system-ui; }
input { display: block; width: 100%; margin: 8px 0; padding: 8px; }
button { padding: 8px 16px; }
.err { color: #b00; }
.hint { color: #666; font-size: 12px; }
</style>
