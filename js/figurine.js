// Figurine du site : un rossignol chanteur en vinyle noir et blanc, posé sur un disque.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export function monte(canvas) {
  const R = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
  R.toneMapping = THREE.ACESFilmicToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  const S = new THREE.Scene(), C = new THREE.PerspectiveCamera(30, 1, .1, 50);
  C.position.set(0, 1.7, 10); C.lookAt(0, .5, 0);
  const pm = new THREE.PMREMGenerator(R); S.environment = pm.fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .5;
  const L = (i, x, y, z) => { const l = new THREE.DirectionalLight(0xffffff, i); l.position.set(x, y, z); S.add(l); return l; };
  const cle = L(2.4, 3, 6, 5); cle.castShadow = true; cle.shadow.mapSize.set(1024, 1024); cle.shadow.radius = 5; cle.shadow.bias = -.0006; cle.shadow.normalBias = .03;
  Object.assign(cle.shadow.camera, { left: -3, right: 3, top: 4, bottom: -3 });
  L(5, -4, 3.5, -4); L(5, 4, 3, -4);

  const mat = (color, roughness, metalness = 0) => new THREE.MeshPhysicalMaterial({ color, roughness, metalness, clearcoat: metalness ? 0 : .8, clearcoatRoughness: .2 });
  const N = mat(0x111113, .32), B = mat(0xf2f2f0, .42), G = mat(0x9a9aa0, .4), M = mat(0xd8d8dc, .22, 1), D = mat(0x050506, .3);
  const G0 = new THREE.Group(), O = new THREE.Group(), T = new THREE.Group(); S.add(G0); G0.add(O);
  const add = (p, g, m, x = 0, y = 0, z = 0, s = [1, 1, 1], r = [0, 0, 0]) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.scale.set(...s); o.rotation.set(...r); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const b = new THREE.SphereGeometry(1, 80, 60), cy = (a, c, h, n = 48) => new THREE.CylinderGeometry(a, c, h, n), co = (r, h, n = 32) => new THREE.ConeGeometry(r, h, n);

  // Socle : un disque vinyle
  add(G0, cy(1.75, 1.8, .16, 96), N, 0, -1.02, 0);
  for (let i = 0; i < 6; i++) add(G0, new THREE.TorusGeometry(.86 + i * .15, .009, 8, 96), G, 0, -.938, 0, [1, 1, 1], [Math.PI / 2, 0, 0]);
  add(G0, cy(.68, .68, .03, 64), B, 0, -.93, 0);

  // Pattes
  for (const s of [-1, 1]) {
    add(G0, cy(.055, .055, .5), G, s * .32, -.7, .08);
    for (const a of [-.5, 0, .5]) add(G0, b, G, s * .32 + Math.sin(a) * .15, -.9, .08 + Math.cos(a) * .16, [.055, .045, .17], [0, a, 0]);
  }
  // Corps, ventre, queue relevée
  add(O, b, N, 0, .22, 0, [.92, .9, .88]);
  add(O, b, B, 0, .16, .27, [.74, .77, .74]);
  for (const a of [-.24, 0, .24]) add(O, b, N, a * 1.7, .78 - Math.abs(a) * .5, -1.12, [.15, .72, .07], [-.6, 0, -a]);
  // Aile gauche ouverte, aile droite sur le micro
  add(O, b, N, -1.08, .62, .06, [.2, .66, .4], [.1, 0, .95]);
  add(O, b, N, -1.3, .5, .04, [.13, .42, .28], [.1, 0, 1.25]);
  add(O, b, N, .9, .2, .3, [.2, .6, .38], [-.75, .25, .35]);
  // Nœud papillon
  for (const s of [-1, 1]) add(O, co(.17, .3), N, s * .16, .8, .82, [1, 1, .6], [-.25, 0, s * Math.PI / 2]);
  add(O, b, G, 0, .8, .86, [.075, .075, .07]);

  // Tête
  O.add(T); T.position.set(0, 1.42, .1);
  add(T, b, N, 0, 0, 0, [.8, .76, .76]);
  for (const s of [-1, 1]) {
    add(T, b, B, s * .26, -.01, .3, [.45, .5, .47]);
    add(T, b, D, s * .29, .03, .735, [.135, .18, .07], [0, s * .33, 0]);
    add(T, b, B, s * .29 + .04, .105, .8, [.046, .054, .02]);
  }
  // Bec ouvert : il chante
  add(T, co(.17, .46), G, 0, -.05, .93, [1.1, 1, .72], [Math.PI / 2 - .32, 0, 0]);
  add(T, b, D, 0, -.19, .8, [.13, .1, .1]);
  const bec = add(T, co(.13, .32), G, 0, -.3, .84, [1.1, 1, .6], [Math.PI / 2 + .5, 0, 0]);
  // Petite huppe
  for (const [x, h, z] of [[-.13, .25, -.02], [0, .34, .04], [.13, .25, -.02]]) add(T, b, N, x, .8, z, [.095, h, .12], [-.45, 0, -x * 3.2]);

  // Micro sur pied
  add(G0, cy(.3, .33, .06), M, 1.02, -.91, .82); add(G0, cy(.03, .03, 1.75), M, 1.02, -.06, .82);
  const mi = new THREE.Group(); mi.position.set(1.02, .74, .86); mi.rotation.set(0, 0, .72); G0.add(mi);
  add(mi, cy(.12, .075, .5), N, 0, -.12, 0); add(mi, cy(.15, .15, .05), M, 0, .15, 0); add(mi, b, M, 0, .31, 0, [.2, .2, .2]);
  add(mi, new THREE.IcosahedronGeometry(.206, 3), new THREE.MeshBasicMaterial({ color: 0x2a2a2e, wireframe: true }), 0, .31, 0).castShadow = false;
  G0.position.y = -.22;

  let ry = -.32, cible = -.32, tire = false, px = 0, vx = 0, saut = 9, visible = true, raf = 0, avant = 0, t = 0, bouge = 0;
  const calme = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const rendu = () => R.render(S, C);
  function pose(dt) {
    t += dt; saut += dt;
    if (!tire) { ry += vx; vx *= .94; if (Math.abs(vx) < .0008 && !calme) ry += ((cible + Math.sin(t * .5) * .3) + Math.round((ry - cible) / 6.2832) * 6.2832 - ry) * Math.min(1, dt * .9); }
    G0.rotation.y = ry;
    if (calme) return;
    const h = saut < .7 ? Math.sin(saut / .7 * Math.PI) : 0;
    O.position.y = h * .42 + Math.abs(Math.sin(t * 2.6)) * .035; O.rotation.z = Math.sin(t * 2.6) * .035;
    T.rotation.set(Math.sin(t * 1.3) * .06 - .06 - h * .2, Math.sin(t * .8) * .12, Math.sin(t * 2.6) * -.06);
    bec.rotation.x = Math.PI / 2 + .42 + Math.max(0, Math.sin(t * 7)) * .22;
  }
  function boucle(n) { raf = 0; const dt = Math.min(.05, (n - avant) / 1000 || 0); avant = n; pose(dt); rendu(); if (visible && !document.hidden && (!calme || tire || Math.abs(vx) > .0008)) lance(); }
  const lance = () => { if (!raf) raf = requestAnimationFrame(boucle); };
  const taille = () => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; R.setPixelRatio(Math.min(2, devicePixelRatio)); R.setSize(w, h, false); C.aspect = w / h; C.fov = w < h ? 30 * Math.min(1.5, h / w) : 30; C.updateProjectionMatrix(); lance(); };
  const ro = new ResizeObserver(taille); ro.observe(canvas);
  const io = new IntersectionObserver(e => { visible = e[0].isIntersecting; if (visible) lance(); }); io.observe(canvas);
  document.addEventListener('visibilitychange', lance);
  canvas.addEventListener('pointerdown', e => { tire = true; px = e.clientX; vx = bouge = 0; canvas.setPointerCapture(e.pointerId); lance(); });
  canvas.addEventListener('pointermove', e => { if (!tire) return; vx = (e.clientX - px) * .011; bouge += Math.abs(e.clientX - px); ry += vx; px = e.clientX; });
  const fin = () => { tire = false; lance(); }; canvas.addEventListener('pointerup', fin); canvas.addEventListener('pointercancel', fin);
  taille();
  return {
    chante() { saut = 0; lance(); }, glisse: () => bouge > 6,
    photo(w, h) { R.setPixelRatio(1); R.setSize(w, h, false); C.aspect = w / h; C.fov = 30; C.updateProjectionMatrix(); G0.rotation.y = -.32; O.position.y = 0; rendu(); return canvas.toDataURL('image/png'); },
  };
}
