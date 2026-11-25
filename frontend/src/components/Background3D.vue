<template>
  <canvas ref="canvas" class="bg3d"></canvas>
</template>

<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref } from "vue";
import * as THREE from "three";

const canvas = ref<HTMLCanvasElement | null>(null);
let renderer: THREE.WebGLRenderer | null = null;
let scene: THREE.Scene | null = null;
let camera: THREE.PerspectiveCamera | null = null;
let points: THREE.Points | null = null;
let frame = 0;
let raf = 0;

onMounted(() => {
  if (!canvas.value) return;
  renderer = new THREE.WebGLRenderer({ canvas: canvas.value, alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);

  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 100);
  camera.position.z = 4;

  const count = 1800;
  const positions = new Float32Array(count * 3);
  for (let i = 0; i < count * 3; i++) positions[i] = (Math.random() - 0.5) * 8;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  const mat = new THREE.PointsMaterial({ size: 0.025, color: 0x6ee7ff, transparent: true, opacity: 0.8, sizeAttenuation: true });
  points = new THREE.Points(geo, mat);
  scene.add(points);

  const light = new THREE.PointLight(0xffffff, 1, 10);
  light.position.set(2, 2, 2);
  scene.add(light);

  const onResize = () => {
    if (!renderer || !camera) return;
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  };
  window.addEventListener("resize", onResize);

  const animate = () => {
    frame += 0.002;
    if (points) {
      points.rotation.y = frame;
      points.rotation.x = frame * 0.3;
    }
    if (renderer && scene && camera) renderer.render(scene, camera);
    raf = requestAnimationFrame(animate);
  };
  animate();

  // cleanup on unmount handled below
  (canvas.value as any).__cleanup = () => {
    window.removeEventListener("resize", onResize);
  };
});

onBeforeUnmount(() => {
  cancelAnimationFrame(raf);
  if (canvas.value && (canvas.value as any).__cleanup) (canvas.value as any).__cleanup();
  if (renderer) renderer.dispose();
  if (points) {
    points.geometry.dispose();
    (points.material as THREE.Material).dispose();
  }
});
</script>

<style scoped>
.bg3d {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
}
</style>
