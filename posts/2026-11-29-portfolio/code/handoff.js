// the 2D canvas keeps drawing the level
const show3  = p >= .42 ? 1 : 0; // the cube
const world3 = p >= .53 ? 1 : 0; // the world
g3d.style.opacity = show3;
cv.style.opacity  = 1 - world3;

// game3d.js: scenery still 2D
if (p < T.walls) {
  ov.add(player);  // a scene: only the cube
  renderer.setClearColor(0x000000, 0);
  renderer.render(ov, ovCam);
  return;
}
