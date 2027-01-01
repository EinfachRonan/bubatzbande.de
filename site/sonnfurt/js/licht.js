// Umgebungslicht für draußen: gleiche Machart wie in der Umkleide, damit Metall und Leder der Figuren im Spiel genauso echt wirken.
import * as THREE from 'three';
export function tageslicht(R, S) {
  const e = new THREE.Scene(), k = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 p; float fl(vec3 d, vec3 m, float r){ return smoothstep(cos(r), cos(r * .5), dot(d, normalize(m))); }
    void main(){ vec3 d = normalize(p), c = mix(vec3(.62, .52, .40), vec3(.34, .46, .66), smoothstep(.0, .55, d.y)); c = mix(c, vec3(.16, .13, .10), smoothstep(.05, -.12, d.y));
    c += vec3(4.6, 3.7, 2.5) * fl(d, vec3(-.35, .8, .65), .5); c += vec3(.8, 1.05, 1.5) * fl(d, vec3(.7, .5, -.7), .7); gl_FragColor = vec4(c, 1.); }` }));
  e.add(k); const g = new THREE.PMREMGenerator(R); S.environment = g.fromScene(e, .02).texture; S.environmentIntensity = .75; g.dispose(); k.geometry.dispose(); k.material.dispose();
}
