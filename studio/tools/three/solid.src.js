// A drawing (SVG lines and shapes) as a glossy 3D object, for the videos. Source of solid.min.js; build it with ./build.sh. How to use it: README.md
//   const paint = Solid(canvas, { svg, color, t0, t1, enter, spins: [t, ...], dir });  paint(seconds)
// Every picture depends only on the time it is given, never on a clock: the renderer asks for frames in any order.
import { Box3, Color, CylinderGeometry, Curve, DirectionalLight, ExtrudeGeometry, Group, Mesh, MeshPhysicalMaterial, NeutralToneMapping, PerspectiveCamera, PMREMGenerator, PointLight, Scene, SphereGeometry, TubeGeometry, Vector3, WebGLRenderer } from "three";
import { SVGLoader } from "three/addons/loaders/SVGLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

class Lift extends Curve { constructor(c) { super(); this.c = c; } getPoint(t, out = new Vector3()) { const p = this.c.getPoint(t); return out.set(p.x, -p.y, 0); } }
const clamp = (x) => Math.max(0, Math.min(1, x)), out3 = (x) => 1 - (1 - x) ** 3, inOut = (x) => (x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2), back = (x) => 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2;
const seen = (c) => c && c !== "none" && c !== "transparent";

/** lines become round bars, filled shapes become thick plates with soft edges */
function build(svg, color) {
  const g = new Group(), mats = new Map(), size = (/viewBox="([^"]+)"/.exec(svg) || [0, "0 0 24 24"])[1].split(/[\s,]+/).map(Number), unit = Math.max(size[2], size[3]) / 24;
  const mat = (c) => { const k = color || c; if (!mats.has(k)) mats.set(k, new MeshPhysicalMaterial({ color: new Color(k), roughness: .26, clearcoat: 1, clearcoatRoughness: .08 })); return mats.get(k); };
  const add = (geo, m, at) => { const o = new Mesh(geo, m); if (at) o.position.copy(at); g.add(o); return o; };
  const bar = (a, b, r, m) => { const d = b.clone().sub(a), n = d.length(); if (n < 1e-4) return; add(new CylinderGeometry(r, r, n, 32), m, a.clone().add(b).multiplyScalar(.5)).quaternion.setFromUnitVectors(new Vector3(0, 1, 0), d.normalize()); };
  for (const p of new SVGLoader().parse(svg).paths) {
    const st = p.userData.style;
    if (seen(st.fill)) {
      const geo = new ExtrudeGeometry(p.toShapes(), { depth: 2.4 * unit, bevelEnabled: true, bevelThickness: .8 * unit, bevelSize: .5 * unit, bevelSegments: 10, curveSegments: 40 });
      geo.scale(1, -1, 1); geo.translate(0, 0, -1.2 * unit); const ix = geo.index, pos = geo.attributes.position;      // the flip turns every triangle inside out: turn them back
      if (!ix) for (const k of ["position", "normal", "uv"]) { const a = geo.attributes[k], n = a.itemSize; for (let i = 0; i < pos.count; i += 3) for (let j = 0; j < n; j++) { const x = a.array[(i + 1) * n + j]; a.array[(i + 1) * n + j] = a.array[(i + 2) * n + j]; a.array[(i + 2) * n + j] = x; } }
      geo.computeVertexNormals(); add(geo, mat(st.fill)); continue;
    }
    if (!seen(st.stroke)) continue;
    const r = Math.max(.6 * unit, st.strokeWidth * .62), m = mat(st.stroke), ball = new SphereGeometry(r, 32, 20);
    for (const s of p.subPaths) {
      const pt = (v) => new Vector3(v.x, -v.y, 0); if (!s.curves.length) continue;
      for (const c of s.curves) {
        const a = pt(c.getPoint(0)), b = pt(c.getPoint(1)); add(ball, m, a); add(ball, m, b);
        if (c.isLineCurve) bar(a, b, r, m); else add(new TubeGeometry(new Lift(c), 72, r, 32, false), m);
      }
      if (s.autoClose) bar(pt(s.curves.at(-1).getPoint(1)), pt(s.curves[0].getPoint(0)), r, m);
    }
  }
  if (!g.children.length) throw new Error("Solid: nothing to build in this SVG (no lines, no filled shapes)");
  const box = new Box3().setFromObject(g), c = box.getCenter(new Vector3()), d = box.getSize(new Vector3()), all = new Group(); g.position.copy(c).negate(); all.add(g); all.scale.setScalar(2 / Math.max(d.x, d.y)); return all;
}

// One 3D renderer for all objects of a page, copied onto each scene's own canvas: Chrome drops the oldest when a page has more than about 16 of them, and those scenes turn white.
let R = null, env = null;
function renderer(w, h) {
  if (!R) {
    R = new WebGLRenderer({ canvas: document.createElement("canvas"), alpha: true, antialias: true, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.toneMapping = NeutralToneMapping;
    env = new PMREMGenerator(R).fromScene(new RoomEnvironment(), .03).texture;
  }
  if (R.domElement.width !== w || R.domElement.height !== h) R.setSize(w, h, false);
  return R;
}

window.Solid = function (canvas, o) {
  const w = canvas.width, h = canvas.height, flat = canvas.getContext("2d"); renderer(w, h);
  const S = new Scene(); S.environment = env; S.environmentIntensity = .42;
  const light = (l, x, y, z) => { l.position.set(x, y, z); S.add(l); };
  light(new PointLight("#fff", 26, 0, 2), -1.9, 2.1, 2.5);            // close to the object, so a flat front gets a soft gradient instead of one even colour
  light(new DirectionalLight("#fff", .55), 1, 1, 5); light(new DirectionalLight("#fff", 2.6), 4, 2, -3); light(new DirectionalLight("#fff", 1.4), -4, -1, -3);
  const cam = new PerspectiveCamera(26, w / h, .1, 50); cam.position.set(0, .35, 6.4); cam.lookAt(0, 0, 0);
  const obj = build(o.svg, o.color), base = obj.scale.x, turn = new Group(); turn.add(obj); S.add(turn);
  const dir = o.dir || 1, spins = o.spins || []; let last = null;
  return function paint(t) {
    if (t === last || t < o.t0 - .05 || t > o.t1 + .05) return; last = t;
    const p = o.enter === false ? 1 : clamp((t - o.t0) / .5), u = clamp((t - o.t0) / (o.t1 - o.t0)); let y = -.66 + .36 * u - 1.9 * (1 - out3(p)), z = p <= 0 ? .001 : Math.max(.001, back(p));      // never square to the camera: the side shows it is solid
    for (const s of spins) { const q = clamp((t - s) / .7); y += 2 * Math.PI * inOut(q); z *= 1 + .1 * Math.sin(Math.PI * q); }
    turn.rotation.set(.16 + .05 * Math.sin(u * 5), dir * y, 0); turn.position.y = .03 * Math.sin(u * 7); obj.scale.setScalar(base * z);
    const r = renderer(w, h); r.render(S, cam); flat.clearRect(0, 0, w, h); flat.drawImage(r.domElement, 0, 0);
  };
};
