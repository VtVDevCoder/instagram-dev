// six extruded blades = the logo
for (let k = 0; k < 6; k++) {
  const shape = new THREE.Shape(blade(k));
  const geo = new THREE.ExtrudeGeometry(
    shape, { depth: .28, bevelSize: .04 });
  blades.push(new THREE.Mesh(geo, mats));
}

// scroll opens it, the mouse pushes it
const open = p * 1.6 + hover * .25;
for (const b of blades)
  b.position.copy(b.userData.base)
    .addScaledVector(b.userData.dir, open);
