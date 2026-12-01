# Robot dog: notes

`dog.html` is one self-contained page. It imports three.js 0.170.0 and three addons (OrbitControls,
RoundedBoxGeometry, RoomEnvironment) from jsDelivr. There are no other files, images or libraries.
Every texture is drawn in code: the wood grain is painted on a canvas and the sounds are synthesized
with WebAudio. The first load needs an internet connection to reach the CDN. If the CDN can't be
reached, the page shows a message instead of a blank screen.

## What was modelled from the photo
- **Body:** a rounded orange shell. Each side has a white panel with the S-shaped step, and a darker
  orange slot with two holes on the lower side. There are dark hip bays with white rims at the four
  corners and black two-lens sensor slots at the front and rear.
- **Hips and legs:** grooved silver hip actuators with bolt rings. The orange thighs are shaped like
  drumsticks, with rounded shoulder caps and bolts. Black cables loop down from the hips, and there
  are silver knee pins. The shins are curved silver plates with a cut-out slot (the truss look), and
  each foot is a black rubber ball under a flared silver collar.
- **Knees:** all four knees bend backwards, as in the photo.
- **Battery:** a dark-grey pack with a lid lip, side latches, four status LEDs and a small carry handle.
- **Head:** a grey stacked neck carries an orange rounded head. The head has a black visor with a
  light bezel, two camera lenses and a small top sensor. White pads sit at the rear sides, with two
  vent slots on each side and an antenna tilted backwards on the right.
- **Colours:** sampled from the photo and then adjusted for PBR lighting. A soft window-style key light
  comes from behind, the room environment gives reflections, and the dog stands on a butcher-block
  workbench.

## What you can do
- Drag to orbit and scroll or pinch to zoom. The camera follows the dog.
- The head tracks the mouse pointer. When the pointer is idle, the dog looks at you with small glances
  around, and while walking it looks where it is going.
- **Click or tap the dog** to pet it: it wiggles, tilts its head and chirps, and its eyes and LEDs glow cyan.
- **Click or tap the table** to call the dog to that spot. It walks there with a trot gait.
- **W A S D or the arrow keys** walk and turn the dog. Shift makes it faster and Q/E sidestep.
- **Tricks**, from the buttons or keys 1–6 and Space: Stand, Sit, Lie down, Give paw (waves its front
  right paw while sitting), Play bow (with a wiggle), Dance and Jump (crouch, take off, fly, absorb
  the landing).
- **Wander** (button or R) makes the dog roam the bench on its own.
- 🔊 turns the synthesized chirps on and off. No sound plays until you have interacted with the page.
- Deep links: `dog.html#sit`, `#lie`, `#paw`, `#bow`, `#dance` or `#wander` open the page already in
  that state.

## How it works
- **Rig:** each leg has three joints: hip roll, hip pitch and knee. An analytic IK solver places the
  rubber feet on the table, keeping the knees bent backwards.
- **Gait:** a trot moves diagonal pairs together. Stride follows speed and turn rate, so the feet
  don't slide, and the body bobs and sways slightly.
- **Poses:** each pose is a set of targets (body height, pitch and roll, and foot offsets) that the
  dog blends towards smoothly. The jump is scripted with a ballistic flight phase.
- **Antenna:** it is on a damped spring driven by the head's acceleration, so it wobbles when the dog
  moves, jumps or dances.

## Choices and assumptions
- The photo shows only the right and front of the dog. I assumed it is left/right symmetric (white
  head pads and LEDs on both sides) and put the antenna on the right side only.
- The tool wall, soldering station and other workshop props in the photo were left out. Only the
  wooden bench and a plain room were kept, so the dog stays the focus.
- Proportions were estimated by eye from the photo, in metres: body about 0.56 × 0.23 × 0.135,
  thigh 0.20, shin 0.21, standing hip height about 0.345.
- The faint cyan glow in the camera lenses (with blinking) is my own addition to make the dog feel
  alive. The photo shows plain dark lenses.

## Checking
I checked the page with `preview` (desktop and phone screenshots), plus temporary copies that opened
straight into sit, paw, lie, bow and dance. My own headless browser couldn't launch inside the
sandbox, so I couldn't drive keyboard walking or the jump in a test. Those were checked by reading
the code only.
