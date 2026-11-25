<template>
  <div class="app-root">
    <Background3D />
    <router-view />
  </div>
</template>

<script setup lang="ts">
import Background3D from "./components/Background3D.vue";
</script>

<style>
:root {
  --bg: #070b1a;
  --surface: rgba(255,255,255,0.06);
  --surface-2: rgba(255,255,255,0.10);
  --border: rgba(255,255,255,0.14);
  --text: #eaf1ff;
  --muted: #9bb0d3;
  --accent: #6ee7ff;
  --accent-2: #a78bfa;
  --danger: #ff6b8a;
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  background: radial-gradient(1200px 800px at 20% -10%, #1a2a5e 0%, transparent 60%),
              radial-gradient(900px 700px at 90% 10%, #3b1d6e 0%, transparent 55%),
              var(--bg);
  color: var(--text);
  min-height: 100vh;
}
.app-root { position: relative; z-index: 1; min-height: 100vh; }
.glass {
  background: var(--surface);
  border: 1px solid var(--border);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-radius: 16px;
}
.btn {
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #070b1a;
  border: none;
  padding: 8px 16px;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  transition: transform .15s ease, box-shadow .15s ease;
}
.btn:hover { transform: translateY(-1px); box-shadow: 0 8px 24px rgba(110,231,255,.25); }
.btn:disabled { opacity: .5; cursor: not-allowed; transform: none; }
.err { color: var(--danger); }
.hint { color: var(--muted); font-size: 13px; }
input, select {
  background: rgba(255,255,255,.05);
  border: 1px solid var(--border);
  color: var(--text);
  padding: 8px 10px;
  border-radius: 10px;
  margin: 4px;
}
table { width: 100%; border-collapse: collapse; }
th, td { padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }
th { color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .05em; }
tr:hover td { background: rgba(255,255,255,.03); }
h2 { margin: 0 0 12px; font-size: 22px; }
h3 { margin: 16px 0 8px; font-size: 16px; color: var(--muted); }
</style>
