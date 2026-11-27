<template>
  <div class="landing">
    <canvas ref="canvas" class="scene"></canvas>
    <section class="hero">
      <div class="hero-inner">
        <span class="eyebrow">RedResidencias UPCH</span>
        <h1>Gestión de residencias profesionales y servicio social</h1>
        <p class="lead">Una sola aplicación conectada a PostgreSQL, MongoDB y Neo4j. Identidad, expedientes y red de contactos en un flujo coherente, con outbox transaccional y reconciliación automática.</p>
        <div class="cta">
          <router-link to="/login" class="btn">Entrar</router-link>
          <a href="#features" class="btn ghost">Ver más</a>
        </div>
      </div>
    </section>

    <section id="features" class="features">
      <div class="feature" v-for="f in features" :key="f.title" :ref="(el) => { if (el) stepEls.push(el as HTMLElement) }">
        <div class="feature-num">{{ f.num }}</div>
        <h3>{{ f.title }}</h3>
        <p>{{ f.desc }}</p>
      </div>
    </section>

    <section class="sequence">
      <div class="seq-pin">
        <div class="seq-progress">
          <div class="seq-bar" ref="seqBar"></div>
        </div>
        <div class="seq-step" v-for="f in features" :key="'seq-'+f.title">
          <div class="seq-num">{{ f.num }}</div>
          <h3>{{ f.title }}</h3>
          <p>{{ f.desc }}</p>
        </div>
      </div>
    </section>

    <section class="stack">
      <h2>Tres motores, una identidad</h2>
      <div class="stack-grid">
        <div class="stack-card glass" v-for="s in stacks" :key="s.name">
          <div class="stack-name">{{ s.name }}</div>
          <div class="stack-role">{{ s.role }}</div>
        </div>
      </div>
    </section>

    <section class="footer">
      <p>RedResidencias UPCH · F0–F7 cerradas · 56 pruebas pasando</p>
    </section>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref } from "vue";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import * as THREE from "three";

gsap.registerPlugin(ScrollTrigger);

const canvas = ref<HTMLCanvasElement | null>(null);
let renderer: THREE.WebGLRenderer | null = null;
let scene: THREE.Scene | null = null;
let camera: THREE.PerspectiveCamera | null = null;
let mesh: THREE.Mesh | null = null;
let raf = 0;

const stepEls: HTMLElement[] = [];
const seqBar = ref<HTMLElement | null>(null);

const features = [
  { num: "01", title: "Identidad canónica", desc: "Un mismo UUID en PostgreSQL, MongoDB y Neo4j. check_consistency.py verifica referencias cruzadas." },
  { num: "02", title: "Outbox transaccional", desc: "Cambios en PG generan eventos en la misma transacción; diff, run y reconcile reparan divergencias." },
  { num: "03", title: "Recomendación por competencias", desc: "Neo4j cruza competencias de estudiantes con las requeridas por proyectos. Monitoreo supera a Cartografía." },
  { num: "04", title: "Ruta de contacto", desc: "Camino dirigido Mateo → Ana (egresada) → Empresa Andina, longitud 2." },
  { num: "05", title: "Autenticación y RBAC", desc: "Argon2id, sesiones revocables, CSRF, roles ESTUDIANTE/COORDINACION/ASESOR." },
  { num: "06", title: "Falla parcial", desc: "Neo4j caído → diff reporta la arista faltante → reinicio → reconcile repara." },
];

const stacks = [
  { name: "PostgreSQL 16", role: "Fuente de verdad: identidad, catálogo, estado, outbox" },
  { name: "MongoDB 8", role: "Expedientes y rúbricas versionadas ($jsonSchema estricto)" },
  { name: "Neo4j 2026", role: "Competencias, contactos, recomendación y rutas" },
];

onMounted(() => {
  if (!canvas.value) return;
  renderer = new THREE.WebGLRenderer({ canvas: canvas.value, alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);

  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 100);
  camera.position.z = 5;

  const geo = new THREE.IcosahedronGeometry(1.4, 1);
  const mat = new THREE.MeshStandardMaterial({ color: 0x6ee7ff, wireframe: true, transparent: true, opacity: 0.35 });
  mesh = new THREE.Mesh(geo, mat);
  scene.add(mesh);

  const light = new THREE.DirectionalLight(0xffffff, 1.2);
  light.position.set(2, 2, 2);
  scene.add(light);
  scene.add(new THREE.AmbientLight(0x404060, 0.6));

  const onResize = () => {
    if (!renderer || !camera) return;
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  };
  window.addEventListener("resize", onResize);

  const animate = () => {
    if (mesh) {
      mesh.rotation.y += 0.003;
      mesh.rotation.x += 0.0015;
    }
    if (renderer && scene && camera) renderer.render(scene, camera);
    raf = requestAnimationFrame(animate);
  };
  animate();

  // Scroll reveals
  gsap.utils.toArray<HTMLElement>(".feature").forEach((el, i) => {
    gsap.fromTo(el, { y: 60, opacity: 0 }, {
      y: 0, opacity: 1, duration: 0.8, delay: i * 0.05,
      scrollTrigger: { trigger: el, start: "top 85%", toggleActions: "play none none reverse" },
    });
  });
  gsap.fromTo(".hero-inner", { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: "power3.out" });
  gsap.fromTo(".stack-card", { y: 40, opacity: 0 }, {
    y: 0, opacity: 1, duration: 0.7, stagger: 0.12,
    scrollTrigger: { trigger: ".stack", start: "top 80%" },
  });

  // Scroll sequence (pinned)
  const seq = document.querySelector(".seq-pin") as HTMLElement;
  if (seq) {
    ScrollTrigger.create({
      trigger: ".sequence",
      start: "top top",
      end: "+=200%",
      pin: ".seq-pin",
      scrub: 1,
      onUpdate: (self) => {
        if (seqBar.value) seqBar.value.style.width = (self.progress * 100) + "%";
        stepEls.forEach((el, i) => {
          if (!el) return;
          const threshold = i / stepEls.length;
          if (self.progress >= threshold) {
            el.classList.add("active");
          } else {
            el.classList.remove("active");
          }
        });
      },
    });
  }

  (canvas.value as any).__cleanup = () => window.removeEventListener("resize", onResize);
});

onBeforeUnmount(() => {
  cancelAnimationFrame(raf);
  if (canvas.value && (canvas.value as any).__cleanup) (canvas.value as any).__cleanup();
  if (renderer) renderer.dispose();
  if (mesh) { mesh.geometry.dispose(); (mesh.material as THREE.Material).dispose(); }
  ScrollTrigger.getAll().forEach((t) => t.kill());
});
</script>

<style scoped>
.landing { position: relative; z-index: 1; }
.scene { position: fixed; inset: 0; z-index: 0; pointer-events: none; }
.hero {
  min-height: 92vh; display: grid; place-items: center; text-align: center;
  padding: 0 24px;
}
.hero-inner { max-width: 820px; }
.eyebrow {
  display: inline-block; padding: 6px 14px; border-radius: 999px;
  background: rgba(110,231,255,.12); border: 1px solid rgba(110,231,255,.3);
  color: var(--accent); font-size: 12px; letter-spacing: .12em; text-transform: uppercase;
}
h1 { font-size: clamp(36px, 6vw, 64px); line-height: 1.05; margin: 18px 0 16px; }
.lead { color: var(--muted); font-size: 18px; line-height: 1.6; max-width: 680px; margin: 0 auto 28px; }
.cta { display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; }
.btn.ghost { background: transparent; color: var(--text); border: 1px solid var(--border); }
.features {
  max-width: 1180px; margin: 0 auto; padding: 80px 24px;
  display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px;
}
.feature { padding: 24px; border-radius: 16px; background: var(--surface); border: 1px solid var(--border); backdrop-filter: blur(12px); }
.feature-num { color: var(--accent); font-weight: 700; font-size: 13px; letter-spacing: .1em; }
.feature h3 { margin: 8px 0 6px; font-size: 18px; }
.feature p { color: var(--muted); font-size: 14px; line-height: 1.6; margin: 0; }
.sequence { min-height: 200vh; padding: 80px 24px; }
.seq-pin { position: sticky; top: 10vh; max-width: 720px; margin: 0 auto; }
.seq-progress { height: 4px; background: rgba(255,255,255,.1); border-radius: 2px; margin-bottom: 24px; overflow: hidden; }
.seq-bar { height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent), var(--accent-2)); transition: width .1s; }
.seq-step { opacity: 0.3; transform: scale(0.95); transition: opacity .3s, transform .3s; margin-bottom: 16px; padding: 16px; border-radius: 12px; border: 1px solid transparent; }
.seq-step.active { opacity: 1; transform: scale(1); border-color: var(--border); background: var(--surface); }
.seq-step .seq-num { color: var(--accent); font-weight: 700; font-size: 13px; }
.seq-step h3 { margin: 4px 0; font-size: 18px; }
.seq-step p { color: var(--muted); font-size: 14px; margin: 0; }
.stack { max-width: 1180px; margin: 0 auto; padding: 60px 24px 80px; text-align: center; }
.stack h2 { font-size: 32px; margin-bottom: 32px; }
.stack-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; }
.stack-card { padding: 24px; text-align: left; }
.stack-name { font-weight: 700; font-size: 18px; }
.stack-role { color: var(--muted); font-size: 13px; margin-top: 6px; line-height: 1.5; }
.footer { text-align: center; padding: 40px 24px; color: var(--muted); font-size: 13px; }
</style>
