// Minimal test scene: proves Three.js runs in the browser. Units are studs (1 stud ≈ 0.28 m).
// The real layout generator replaces the placeholder blocks later.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const MAP = 12000; // studs per side (the planned Neo-Shibuya map)
const hud = document.getElementById("hud");

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(window.devicePixelRatio);
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05060a);
scene.fog = new THREE.Fog(0x05060a, 2000, 9000);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 1, 20000);
camera.position.set(1800, 1400, 1800);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0, 0);
controls.update();

scene.add(new THREE.HemisphereLight(0x8899ff, 0x111122, 1.2));
const sun = new THREE.DirectionalLight(0xffffff, 1.5);
sun.position.set(1000, 2000, 500);
scene.add(sun);

// Ground and a 500-stud grid over the whole map.
const ground = new THREE.Mesh(new THREE.PlaneGeometry(MAP, MAP), new THREE.MeshStandardMaterial({ color: 0x14161f }));
ground.rotation.x = -Math.PI / 2;
scene.add(ground);
scene.add(new THREE.GridHelper(MAP, MAP / 500, 0x00d0ff, 0x223044));

// Placeholder blocks: a few towers around a crossing, neon colours.
const colours = [0xff2d95, 0x00e5ff, 0xb44cff, 0xffc83d];
for (let i = 0; i < 40; i++) {
	const w = 60 + Math.random() * 120, h = 80 + Math.random() * 600, d = 60 + Math.random() * 120;
	const box = new THREE.Mesh(
		new THREE.BoxGeometry(w, h, d),
		new THREE.MeshStandardMaterial({ color: 0x1b1f2e, emissive: colours[i % 4], emissiveIntensity: 0.15 }),
	);
	const a = (i / 40) * Math.PI * 2, r = 300 + Math.random() * 900;
	box.position.set(Math.cos(a) * r, h / 2, Math.sin(a) * r);
	scene.add(box);
}

addEventListener("resize", () => {
	camera.aspect = innerWidth / innerHeight;
	camera.updateProjectionMatrix();
	renderer.setSize(innerWidth, innerHeight);
});

let frames = 0;
renderer.setAnimationLoop(() => {
	controls.update();
	renderer.render(scene, camera);
	frames++;
	if (frames % 30 === 1) {
		const text = `three r${THREE.REVISION} · ${frames} frames · ${renderer.info.render.triangles} triangles`;
		hud.textContent = text;
		document.body.dataset.status = text; // read by the headless test
	}
});
