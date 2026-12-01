# Design & Implementation Notes (`dog.html`)

## 1. Visual Fidelity & Unseen Angles
- **Primary Reference (`robot-dog.png`)**: Every visible structural feature of the quadruped robot was modeled procedurally in Three.js (`0.170.0`) using beveled `ExtrudeGeometry`, `LatheGeometry`, `TubeGeometry`, `RoundedBoxGeometry`, and custom parametric lofted `BufferGeometry`:
  - **Torso**: Smooth rounded-capsule mid-torso with molded two-tone burnt-orange and off-white side panels (including the diagonal step-down chamfer and recessed belly screw pockets), narrow orange front nose bridge with recessed dual-IR pill sensor, and open dark mechanical actuator bays framed by off-white C-arch rims.
  - **Top Battery Pack & Handle**: Matte charcoal beveled battery pack with four ribbed vertical side clamping straps, four softly pulsing green charge-indicator LEDs, two front latch tabs, a low-profile angled carry handle ahead of the pack, and a small rear deck latch bump.
  - **Neck & Head**: Compact two-axis pan-tilt gimbal supporting a chunky rounded orange head with rear-side off-white ear pads, recessed cheek indicator slots, a recessed matte-black camera visor framed by an off-white inner bezel and orange outer hood, dual layered stereo camera lenses with specular catchlights, a pill-shaped forehead ToF sensor bar, and a rear-tilted tapered rubber antenna with damped spring physics.
  - **Hip Actuators & Four Legs**: Full-length machined brushed-aluminum cylindrical hip actuators with central split seams, radial flange lugs and stainless bolts, hanging black braided power cable loops, sculpted teardrop orange thighs with three recessed shoulder hex screws and off-white inner structural backing plates, exposed stainless knee pivot hubs, S-curved cast-aluminum lower legs with trussed knee pockets, central flutes, teardrop ankle cutouts, flared ankle bells, and matte-black rubber ball paws.
- **Artistic Completion of Unseen Rear**: Since `robot-dog.png` shows the front-right 3/4 view, the unseen rear tail end mirrors the front C-arch actuator bays cleanly and adds a matching compact dark rear cap with a subtle recessed amber status strip.
- **Workbench & Lighting**: Procedural butcher-block honey-oak wood grain and roughness maps on a grounded tabletop, lit with warm sunlit key light from the front-right window direction, cool sky fill, warm rim separation, `RoomEnvironment` PMREM reflections, PCF soft shadows, and height-responsive contact shadows beneath all four paws.

## 2. Kinematics & Interactive Play Choices
- **Analytical 3D Leg Inverse Kinematics**: All four legs use an exact closed-form 3-DOF solver (hip abduction + all-elbow-back 2-link sagittal IK) with `L1 = 0.225` and `L2 = 0.275`, ensuring grounded rubber paws remain firmly planted on the workbench (`y = 0`) across stance height changes, pitch/roll tilting, trotting, sitting, play-bowing, and 3-legged paw waving.
- **Playful Controls & Interactions**:
  - **Orbit / Zoom / Pan** (`OrbitControls`) with responsive desktop and portrait mobile framing so the full robot dog fits cleanly on load at both widths.
  - **Action Dock**: `Stand`, `Trot` (diagonal quadruped gait), `Sit`, `Play Bow`, `Wave Paw`, `Hop` (coiled jump + landing compression), and `Toss Ball`.
  - **Direct Scene Interaction**: Click/tap the wooden workbench to toss a bouncy toy ball that Robo-Pup tracks with its stereo camera head, trots over to, and playfully nudges; click/tap the robot dog directly to pet it (happy bounce, head nuzzle, eye-ring pulse, and antenna wiggle).
  - **Keyboard Support**: `WASD` / Arrow keys to steer and trot around the workbench (clamped safely inside tabletop bounds), `Space` to hop, `1–5` for modes, `R` to reset.
  - **Collapsible `Tune` Drawer**: Camera presets (`Photo Angle`, `Front Face`, `Right Side`, `Overhead`), `Look at Cursor` toggle, `Auto Turntable` toggle, and live sliders for stance height, body pitch/roll, and head pan/tilt.
  - **Synthesized Web Audio**: Optional zero-asset Web Audio API robotic chirps, muted by default and toggleable via the top `Sound` button.

## 3. Technical Constraints
- Single self-contained HTML file (`dog.html`) with zero external images, audio, fonts, or third-party libraries beyond Three.js `0.170.0` (`three.module.js` and its `examples/jsm` addons `OrbitControls`, `RoomEnvironment`, and `RoundedBoxGeometry`) imported via an ES module import map from `https://cdn.jsdelivr.net/npm/three@0.170.0/...`.
