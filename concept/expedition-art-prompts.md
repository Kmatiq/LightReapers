# Lightreapers: The Gate on Mars – art prompts for the expedition

Same workflow as the ships: generate each image, save it as PNG with the file name given, and send it to me. I remove the green background, rotate and scale.

## New for the prototype "The Landing" (December 2026)
These are the last things in the squad-shooter prototype that are still drawn in code. Everything else there already uses your images. Use the shared top-down style and the green background further down, as for all props. Send them as PNG with the file names below, and I wire them in.

| Priority | File | What it is | Where it is seen |
|---|---|---|---|
| 1 | `turret_base.png` | Sato's turret, the base (does not turn) | wherever Sato deploys it |
| 1 | `turret_gun.png` | Sato's turret, the gun head (turns toward targets) | on top of the base |
| 1 | `ram.png` | Harvester ram, armoured charger with a front shield | comes through the vents at the gate and the evacuation |
| 1 | `dropship.png` | the dropship from above, nose up | landing and pickup |
| 1 | `dropship_ramp.png` | the open loading ramp | below the ship's tail when it has landed |
| 2 | `gate_half.png` | one half of the sliding gate (the game mirrors it for the other half) | the sealed gate Sato opens |
| 2 | `vent.png` | Harvester vent, a burrow hole in the wall | about 10 in the temple, where waves come out |
| 2 | `prop_brazier.png` | ancient stone fire bowl (the game draws the flames) | 11 along the halls |
| 3 | `nade.png` | frag grenade | the thrown grenade |
| 3 | `flare.png` | burning signal flare stick | the flare (E) |

**Turret base** (`turret_base.png`)
```
a compact deployable sci-fi sentry turret base seen from directly above, a round squat platform of dark gunmetal with three short folding legs spread out, pink and purple trim and small pink status lights around the rim, a round empty mount in the middle where the gun sits, no gun, symmetrical
```

**Turret gun** (`turret_gun.png`)
```
a compact sci-fi sentry gun head seen from directly above, a small rounded armoured housing of dark gunmetal with pink trim, a single short twin-barrel gun pointing toward the top of the image, a small pink sensor eye on the front, an ammunition box on the back, centred on its pivot point
```
*Tip:* the gun head should be smaller than the base, about 60% of its width, and its pivot (the round middle) in the centre of the image.

**Ram** (`ram.png`)
```
a large armoured biomechanical alien beast seen from above, Harvester creature, low heavy body of dark purple and black chitin, a huge curved bone-white shield plate covering the whole front like a battering ram, six thick short legs, glowing magenta weak spots along the back behind the shield, menacing and heavy
```
*Tip:* the shield at the front is the point: bullets bounce off it, so it must read clearly as one big pale plate, and the back should look soft and glowing.

**Dropship** (`dropship.png`) – tall image, about 3:4
```
a sci-fi military dropship seen from directly above, nose pointing toward the top of the image, long white and light grey armoured hull with dark panel lines, short swept wings at the back, two big round engine nozzles at the rear, orange stripes across the hull and on the wing tips, a dark cockpit window at the front, a closed rear hatch at the back, rugged and practical, symmetrical
```

**Loading ramp** (`dropship_ramp.png`) – tall narrow image, about 1:1.2, ramp running from the top of the image down
```
an open metal loading ramp of a dropship seen from directly above, a flat rectangular ramp of grey ribbed steel plates with anti-slip grooves, orange hazard stripes along both edges, small amber guide lights at the bottom corners, the top end attaches to the ship
```

**Gate half** (`gate_half.png`) – wide image, about 3:1
```
one half of a heavy sliding temple gate seen from directly above, a thick long slab of red-brown carved stone reinforced with dark bronze bands, a glowing cyan seam along one long edge, half of a cyan geometric seal at the short end where it meets the other half
```

**Vent** (`vent.png`)
```
an alien burrow hole broken through an ancient stone floor seen from directly above, a dark ragged opening ringed by cracked red-brown stone, wet purple organic tissue and tendrils around the edge, faint magenta glow deep inside
```

**Brazier** (`prop_brazier.png`)
```
an ancient round stone fire bowl seen from directly above, red-brown carved stone basin on a bronze ring, filled with glowing embers and charcoal, no flames, carved geometric pattern on the rim, symmetrical
```

**Frag grenade** (`nade.png`)
```
a small sci-fi frag grenade seen from above, a rounded dark olive casing with segmented grooves, an orange band and a small glowing orange light, a metal pin ring on top
```

**Flare** (`flare.png`)
```
a burning red emergency signal flare stick lying on the floor seen from above, a short red plastic tube with a white cap, a bright red-pink burning tip pointing toward the top of the image
```

**Flamethrower on the floor** (`item_flamer.png`)
```
a heavy sci-fi flamethrower lying on the floor seen from above, two rust-red fuel tanks strapped side by side, a short gunmetal nozzle pointing toward the top of the image with a tiny blue pilot flame, orange hazard stripes
```

**Grenade launcher on the floor** (`item_launcher.png`)
```
a chunky sci-fi grenade launcher lying on the floor seen from above, olive green and dark grey, a fat short barrel pointing toward the top of the image, a six-round revolving drum in the middle, orange ring around the muzzle
```
*Until these arrive, the game draws simple placeholder icons for both. The sun lance already uses `item_lance`.*

**Kept in code (no image needed):** fire, smoke, bullets, acid, explosions, blood and scorch marks, light, fog, Hale's heal field and the dead creatures (the game darkens the living sprites). These look better animated than as pictures.

## New for Expedition 2: the Vault (December 2026)
Expedition 2 is playable now with drawn placeholders. These images replace them. Use the shared top-down style and the green background further down, as for all props. Send them as PNG with the file names below, and I wire them in.

| Priority | File | What it is | Where it is seen |
|---|---|---|---|
| 1 | `colossus.png` | the big Martian guardian, the boss of the vault | the guardian's hall |
| 1 | `reaper.png` | Harvester ground soldier | the tunnels, the hangar, the last holdout |
| 2 | `prop_well.png` | Martian light well, seen from above | 2 in the light wells room |
| 2 | `prop_echo.png` | pedestal of the Echo, the hologram that speaks | the vault |
| 3 | `prop_cradle.png` | empty ship cradle, long frame | 3 in the ark hangar |
| 3 | `mural2.png` | relief: ships fleeing toward a blue planet | the murals in the ark hangar |

**Colossus** (`colossus.png`)
```
a huge ancient Martian guardian robot seen from directly above, broad heavy body of red-brown carved stone plates joined by bronze, massive shoulders and two thick arms reaching forward, small head toward the top of the image, a round chest plate in the middle with a carved geometric symbol of a small figure beside a large figure, faint cyan glow in the seams, very heavy and old
```

**Harvester soldier** (`reaper.png`)
```
an alien insectoid soldier seen from directly above, sleek pearly white chitin shell with a soft iridescent sheen, long narrow body, four thin jointed legs, a long organic gun arm reaching forward toward the top of the image, a glowing magenta core in the middle of its back, elegant and menacing
```

**Light well** (`prop_well.png`)
```
an ancient round Martian machine set into a stone floor, seen from directly above, a thick ring of red-brown carved stone with bronze vents around the edge, a deep dark shaft in the middle with a dormant amber crystal at the bottom, circular and symmetrical
```

**Pedestal of the Echo** (`prop_echo.png`)
```
an ancient hexagonal Martian pedestal seen from directly above, dark red-brown stone with bronze inlays, a round lens of pale cyan crystal in the centre, carved concentric rings and small glowing cyan runes around the edge, symmetrical
```

**Ship cradle** (`prop_cradle.png`) – tall image, about 1:2.5, long side up and down
```
an empty ancient launch cradle for a long spaceship, seen from directly above, two long parallel rails of red-brown stone and bronze with curved ribs between them like a ribcage, thin cyan light strips along the rails, empty in the middle, very long and narrow
```

**Relief of the flight** (`mural2.png`) – wide format 2:1, seen from the front, no green background
```
a long ancient carved stone relief seen straight from the front, red-brown stone, long slender ships lifting from cradles while a city burns behind them, the ships fly toward a small blue planet, small figures held in large hands, faint cyan glow in the carvings, flat lighting
```

## New recruits who replace the fallen (portraits, 5:6)
They show up in the squad picker when someone dies. Until there is a portrait they show initials. Use the shared portrait style at the bottom of this file. Save as `portratt/<name>.png`.

**Tomas Novak** (`novak.png`), soldier, replaces Osei
```
a young Czech man in his early 20s, fresh army recruit, short buzzed light brown hair, nervous determined expression, olive green armor that looks brand new and slightly too big, a bandage on one hand
```

**Ana Mendez** (`mendez.png`), technician, replaces Sato
```
a young Mexican woman in her early 20s, engineering recruit, dark hair in a messy bun with a pencil stuck in it, bright curious eyes, purple and grey tech vest full of tools, small scanner goggles on her forehead
```

**Daniel Okafor** (`okafor.png`), medic, replaces Hale
```
a young Nigerian man in his mid 20s, newly trained field medic, short black hair, gentle worried eyes, white and grey medical armor with a cyan cross, a stethoscope around his neck
```

**Elsa Lund** (`lund.png`), sniper, replaces Volkova
```
a young Swedish woman in her early 20s, sniper recruit, blond hair in a tight braid, calm pale blue eyes, dark grey camouflage armor, a scope hanging from a strap at her shoulder
```

## Delivered earlier (kept for reference)
The prompts for the statue, console, body, floor, wall and mural are further down in this file. The new ones are here. Use the shared top-down style and the green background as for all props.

**Door** (`door.png`)
```
a massive closed ancient Martian stone door seen from directly above, a thick rectangular slab of red-brown carved stone set in a bronze frame, a glowing cyan geometric seal in the middle, wider than it is deep (about 3:1)
```

**Sign tablet** (`item_glyph.png`)
```
a small square ancient stone tablet lying on the floor seen from above, red-brown stone, one carved geometric symbol glowing soft cyan
```

**Power cell** (`item_cell.png`)
```
a small cylindrical sci-fi power cell lying on the floor seen from above, dark grey metal casing with a glowing amber core visible through a window, handle on top
```

**Medkit** (`item_med.png`)
```
a compact white and light grey medical kit case seen from above, a bright green cross on the lid, rounded corners, small handle
```

**Shotgun on the floor** (`item_shotgun.png`)
```
a futuristic pump-action shotgun lying on the floor seen from above, dark gunmetal and orange details, pointing toward the top of the image
```

**Sun lance on the floor** (`item_lance.png`)
```
an ancient alien beam weapon lying on the floor seen from above, long and slender, pale gold and bronze metal with a glowing warm white crystal at the front, pointing toward the top of the image
```

**Martian shield generator** (`item_relic.png`)
```
an ancient Martian device seen from above, a round bronze and stone disc with concentric rings, a softly glowing cyan crystal sphere in the centre, small carved runes around the edge
```

**Tip:** the pickups are small in the game, so simple, clear shapes with one bright glowing part read best.

---

## Rules for every top-down image (characters, creatures, props)
- Seen **exactly from directly above** (bird's-eye view), not from the side or at an angle.
- **Facing up**: the front of the character, creature or object points to the top of the image.
- **Flat pure green background** (#00FF00), no shadow on the ground, no glow outside the figure.
- Square image, 1:1, ideally 1024 × 1024.
- If you get a side view, add: *"strict overhead view, camera pointing straight down, like a top-down shooter game sprite"*.

### Shared style (put first in every top-down prompt)
```
Top-down game sprite, seen exactly from directly above (bird's-eye view, camera pointing straight down), facing toward the top of the image, centered with margin, semi-realistic digital painting, detailed, soft overhead lighting, isolated on a perfectly flat solid pure green background (#00FF00), no shadow, no glow, no text,
```

### Avoid (negative prompt)
```
side view, front view, perspective, isometric, tilted, cropped, background scenery, floor, shadow on background, glow, text, watermark, multiple figures
```

---

## Characters seen from above
The weapon or tool points up. The head, shoulders and backpack are what you see most from above.

**Rask** (`top_rask.png`)
```
a female soldier seen from above, short black hair with a teal streak, dark grey armored flight suit with orange stripes on the shoulders, holding a compact carbine with a bright flashlight mounted under the barrel pointing forward
```

**Osei** (`top_osei.png`)
```
a broad male soldier seen from above, short dark hair, heavy olive-green armor with big shoulder plates, holding a large assault rifle pointing forward, ammunition pouches on the back
```

**Sato** (`top_sato.png`)
```
a female engineer seen from above, white hair in a high ponytail with pink tips, purple tech jacket with pink trim, holding a compact submachine gun forward, tool belt and a small glowing pink hacking device on the back
```

**Hale** (`top_hale.png`)
```
a female field medic seen from above, short blond hair, white and light grey armor with a cyan cross on the backpack, holding a pistol forward, medical pouches on the belt
```

**Volkova** (`top_volkova.png`)
```
a female sniper seen from above, dark hair in a tight bun, dark grey and purple camouflage armor, holding a very long sniper rifle pointing forward, a hood pulled down on the shoulders
```

**Berg** (`top_berg.png`)
```
a young male archaeologist seen from above, messy brown hair, dusty khaki field clothes, a big backpack with rolled maps, holding a lantern forward
```

**Saarinen** (`top_saarinen.png`)
```
a female archaeologist seen from above, long wavy auburn-red hair, dusty khaki field shirt, holding a glowing data tablet forward, a small satchel on the back
```

---

## Creatures
**Larva**, Harvester swarm creature (`larva.png`)
```
a small biomechanical alien larva seen from above, segmented pale purple and black carapace, six short legs, pincer mandibles at the front, small glowing magenta spots along the back
```

**Spitter**, Harvester (`spitter.png`)
```
a bulbous biomechanical alien insect seen from above, dark purple armored shell, a large swollen acid sac on the back glowing magenta, four legs, a short spout at the front
```

**Hive node**, Harvester (`hive.png`)
```
an organic alien hive pod cluster seen from above, rooted into the floor, dark purple fleshy pods around a large glowing magenta core, tendrils spreading outward, menacing
```

**Martian guardian** (`guardian.png`)
```
an ancient Martian guardian automaton seen from above, hexagonal body made of weathered red-brown stone and dark bronze metal, two heavy arms, carved geometric runes glowing cyan, a single cyan eye at the front
```

---

## Props (seen from above)
**Pillar** (`prop_pillar.png`)
```
a round ancient stone pillar seen from directly above, carved red-brown stone with geometric engravings around the top
```

**Rubble** (`prop_rubble.png`)
```
a pile of broken red-brown stone blocks and rubble seen from above, dust, cracked pieces
```

**Fallen column** (`prop_column.png`)
```
a fallen broken stone column lying on its side seen from above, cracked into three pieces, red-brown carved stone
```

**Tent** (`prop_tent.png`)
```
a torn orange expedition tent seen from above, dusty fabric, guy ropes, a small lamp next to it
```

**Rover wreck** (`prop_rover.png`)
```
a wrecked six-wheeled exploration rover seen from above, white and orange panels, one wheel missing, solar panel on top cracked
```

**Crates** (`prop_crates.png`)
```
a stack of grey and orange expedition supply crates seen from above, one crate open with tools
```

**Console** (`prop_console.png`)
```
an ancient alien console seen from above, curved dark stone with inlaid metal and glowing cyan symbols on top
```

**Statue** (`prop_statue.png`)
```
a kneeling ancient humanoid stone statue seen from directly above, head bowed, red-brown stone, cyan glowing eyes
```

**Body of a team member** (`prop_body.png`)
```
a fallen astronaut in a dusty white spacesuit lying face down seen from above, cracked helmet visor, no blood
```

---

## Surfaces
Square, seamless (tileable), flat lighting, seen exactly from above.

**Floor** (`tile_floor.png`)
```
seamless tileable texture of ancient Martian stone floor seen from directly above, large worn red-brown stone slabs with faint geometric engravings, dust in the cracks, flat even lighting, no perspective, no shadows
```

**Wall top** (`tile_wall.png`)
```
seamless tileable texture of rough dark red-brown carved stone blocks seen from directly above, the top of thick ancient walls, flat even lighting, no perspective
```

**Mural** (`mural.png`), wide format 2:1, seen from the front
```
a long ancient carved stone relief seen straight from the front, red-brown stone, figures of tall humans fleeing toward a blue planet in arc-shaped ships, a large ring-shaped gate above them, faint cyan glow in the carvings, flat lighting, no background
```

---

## Portraits (same style as the earlier portraits, 5:6)
Start with this shared style:
```
Head-and-shoulders portrait, semi-realistic digital painting, sci-fi game character art, highly detailed face, attractive, cinematic key light from the left, strong orange rim light from the right, dark deep-space background with soft nebula glow, centered, looking slightly toward the viewer, sharp focus,
```

**Jonas Berg** (`berg.png`)
```
a handsome young Swedish man in his late 20s, xenoarchaeology doctoral student, messy brown hair, light stubble, kind tired eyes, dusty khaki field jacket over a grey t-shirt, a scratch on his forehead, round glasses pushed up on his head
```

**Dr. Lena Hale** (`hale.png`)
```
a beautiful British woman in her early 30s, field medic, short blond hair, calm confident expression, white and grey armored medical vest with a cyan cross, the collar open showing a fitted black top with tasteful cleavage
```

**Corporal Nadia Volkova** (`volkova.png`)
```
a striking Russian woman in her late 20s, sniper, dark hair in a tight bun, sharp grey eyes, cool focused expression, dark camouflage armor with the jacket half unzipped over a black tank top showing tasteful cleavage, a thin scar on her chin
```
