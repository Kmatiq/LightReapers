# The look

Contents: 1 Palette · 2 Skies by chapter · 3 Sun and planets · 4 Ships and light · 5 Shots and explosions · 6 The gate · 7 HUD · 8 Title · 9 Expeditions

## 1. Palette

| Use | Colour |
|---|---|
| Deep space | `#02070b` to `#0a1c22` (teal black, never purple) |
| Dust in space | rust `#5a2c18`, seen only where light reaches |
| Human light | amber `#ffb547`, hot core `#fff4d8` |
| Harvesters | magenta `#ff4f9a`, violet hulls |
| Court | ice `#8fd8ff`, old gold `#c9a24a` |
| Sowers | bone `#efe3c4`, pale gold `#ffe2a0` |
| Martian signs | teal `#7fe8ff` |

## 2. Skies by chapter

One wide painted sky per chapter, with no visible tiling. Clouds are soft and dark in the middle where the fighting is, richer towards the edges. Stars come from code in three depths, with few large ones and many tiny ones. Near dust moves faster than the ships, which is what gives a feeling of speed.

- **Chapter 1, the gate.** Teal and rust, like the intro. A magenta glow spreads through the sky a little more every round, so round 11 feels wrong before anybody says so.
- **Chapter 2, the Court.** Colder, blue black. A vast dark ring with twelve lamps slides in behind the planets, closer for each act. It is the size of an orbit. It should make the player feel small.
- **Chapter 3, grown wild.** Ash and pale gold. Slow drifting spores. Thin roots of light reach across the sky.

## 3. Sun and planets

- The Sun is alive: slow churning surface from pre-rendered frames, dark spots, soft streamers, a flare at the edge now and then. No hard beams, no flat line through it.
- Planets are drawn a little larger than their gameplay size. They have an air glow on the sunny side, a soft edge between day and night, clouds that move, and city lights on Earth's night side. Saturn's ring has gaps and a shadow.
- Earth is the thing we protect, so it is the prettiest object in the game. When it is hurt it smokes and burns (`burnNow`), and its lamps follow the story (`lampNow`).
- The planet maps are flipped once when they load, because the globe is drawn from the inside of the map. Without it every continent is mirrored. `tests/feel.js` checks it.

## 4. Ships and light

- The owner's sprites are stored at 6 px per unit but drawn at 1 to 3. Always draw from the smaller stored copies (`mips`), or the paint turns to grain.
- Ships carry a rim of light on the side facing the Sun, and go darker on the other.
- The hero is never pure white. Damage flashes are short and tinted.
- Engines leave ribbons of light that fade, amber for us and magenta for them. Movement should draw something beautiful.

## 5. Shots and explosions

- Shots are thin with a hot core and a soft tail. Bigger damage gets longer and brighter, not fatter.
- An explosion has a rhythm: one frame of white, a fireball that rolls and cools, sparks that outrun it, pieces of the real ship tumbling with glowing edges, smoke that drifts, a ring that bends the sky. Small enemies get a third of that.
- Fire frames come from a real fluid simulation baked by `tools/`, tinted per side.

## 6. The gate

The most important object in chapter 1, visible from far away. A swirl of magenta light with threads being pulled in, and **twelve lamps around the rim** that show the docket from the first round (see `story.md`). It has a slow heartbeat. When something big is coming, the heartbeat speeds up before anything appears.

## 7. HUD

- Corners only. Nothing on the hero, nothing over Earth.
- Labels in the world give way to each other and to the panels. A label that has nowhere to go is not drawn.
- Banners sit in the top third, never across the fight.
- Fewer frames and boxes. Numbers may sit straight on the dark.

## 8. Title

One picture, one name, one button. Earth asleep with its city lights on, the Sun about to rise behind it, and far away a small magenta light on Mars that should not be there. No HUD and no demo fight. The Ring of Twelve shows how far the player has come.

## 9. Expeditions

- The lamp is the only thing the player trusts. Its light stops at walls and props, and things in it throw long moving shadows.
- Light is multiplied onto the scene with colour: warm lamp, orange braziers, blue crystals, a white blink from every shot. Unlit ground is nearly black, with a hint of colour.
- Walls stand up. They lean away from the middle of the screen, dark on top, lit on the face that sees the lamp.
- Landing sites are the first thing you see of a new world, so give them a horizon feeling: low sun, long shadows, rocks, tracks, dust blowing past, a shadow shaped like the ship.
- Mars is rust and teal. Triton is blue white with black cracks. They must never look like the same place in another tint.

How it is drawn now (`concept/prototyp-expedition.html`), in this order:

1. **Floor** from painted chunks (`chunk`), with cracks, contact shadows and carvings baked in.
2. **Landing site** from pictures made by `tools/mark.py` (`land`, `topPic`), under a low sun. `SUN` in the engine and the light in the script must point the same way.
3. **Things with height**: pillars, gates and walls lean away from the middle of the screen (`rise`, `drawWalls`, `RISE`).
4. **Light** (`drawLight`): one picture a third of the screen's size, multiplied over everything. Rays stop at walls, closed gates and tall props (`sight`, `fan`). Lamps and fires that don't move are baked once (`stillLight`). Creatures throw their own outline as a shadow (`throwShadow`).
5. **Haze** (`drawHaze`): mist and the lamp's beam, made small and laid over the frame once. Skipped when `lean()` says the device is weak.
6. **What shines by itself**: muzzle flashes, eyes, crystals, the lamps of the Ring of Twelve.

To add a light, call `lite` or `add` inside `drawLight`. Do not paint a glow on the floor: a glow brightens the air, a light shows the stone.
