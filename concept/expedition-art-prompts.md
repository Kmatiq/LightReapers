# Lightreapers: The Gate on Mars – art prompts for the expedition

Same workflow as the ships: generate each image, save it as PNG with the file name given, and send it to me. I remove the green background, rotate and scale.

## What is still missing (25 December 2026): 1 image

Only `prop_ice` is left (prompt under New for Expedition 3). The game draws the ice crystals in code, and the tries so far looked flat and too white next to the floor. Everything else on the list has been delivered. The prompts are kept below in case an image needs a new try. Candidates if you want to polish: `archivist` and `m_visitors` (looks a little like a picture book).

What works best in ComfyUI: draw a rough guide sketch with few, big shapes, and only name what is in the sketch. Denoise about 0.6 and depth 0.7 keep the layout.

## Opening films and story scenes (not missing, but you can do better)

These nine pictures are made by a script (`tools/film.py`) and are in the game. Paint over any of them if you like: 1600 x 900, the same look as your eight pictures for the first film, saved under the same name in `concept/intro`. Keep the lower fifth calm, because the text sits there. On a phone held upright only the middle third or so shows, so let the most important thing stand by itself.

Put this first in every prompt:
```
cinematic science fiction concept painting, teal black space with rust coloured dust, warm amber human light, strong silhouettes, visible brushwork, volumetric light, 16:9
```

| File | Shown | Prompt |
|---|---|---|
| `c2_1` | Chapter 2 film, year 2249 | the night side of Earth covered in city lights seen from orbit, a huge chain of cylindrical orbital cities with thousands of small amber windows arching from the left foreground over the horizon, a thin blue atmosphere and the first glow of sunrise |
| `c2_3` | Chapter 2 film, Neptune | a lonely human space station with a rotating ring of lit windows, gold solar panels and an enormous listening dish pointing out into the dark, deep blue Neptune filling the right half, the Sun only a bright star |
| `c2_4` | Chapter 2 film, "We expected an army", and the first hearing | hundreds of identical diamond shaped alien ships in perfect rows into the distance, each with one cold white light, in the middle a gigantic octagonal ship open at the top like an amphitheatre with rows of seats and thin gold lines, a small warm human station in the lower left |
| `c2_5` | Chapter 2 film, "They brought a courtroom", the verdict and the hearing | twelve colossal hooded judges standing in a half circle in blue mist, each with a glowing lamp instead of a face, four of the lamps dark (the first, fourth, ninth and last), the seventh one gold, the eleventh far too bright, in front of them one very small human spaceship seen from behind with two warm engines |
| `c1_9` | The last words of chapter 1 | the same twelve judges in complete darkness, only their lamps visible, the seventh one gold |
| `c2_7` | Chapter 2, when Vael asks a question | close-up of Vael, hooded, a smooth black mirror mask with one violet crack, gold hem and collar, violet light along the edge, a tiny human ship far off to the left and its light reflected in the mask |
| `c3_1` | Chapter 3 film, year 2250 | the ring of orbital cities again from another side, the Sun rising behind Earth, hopeful |
| `c3_3` | Chapter 3 film, off Samoa | a small fishing boat on a calm sea at night, two people on deck pointing up, one amber light hanging much too low in the sky, its reflection in the water |
| `c3_4` | Chapter 3 film, the title | a long row of huge alien lanterns of dark bronze with burning ember cores hanging in orbit above the night side of Asia, the nearest one very close on the right |

## Chapter 3, act 2: The Appeal
**The Granary** (`granary.png`), green background, seen straight from above, square. The biggest thing in the game so far, and expedition 5 takes place inside it, so its look sets the style there too
```
a colossal round ancient alien storage ship seen from directly above, a flat disc of dark worn bronze and old ivory, concentric rings packed with thousands of tiny glowing jars of warm golden light, a sealed round door of pale gold in the exact centre, three heavy curved armour plates around the rim, fine engraved lines, silent, beautiful and frightening, symmetrical
```

**A lock on the Granary** (`lock.png`), green background, seen straight from above, small in the game, so keep the shape simple
```
an alien lock seen from directly above, a thick hexagonal pale gold and bronze housing, a heavy open ring around a glowing white glass core, engraved edges, simple bold silhouette, symmetrical
```

## Expedition 4: The Singing Seal
**The Tender** (`tender.png`), green background, top-down, facing up, with the shared top-down style. A Sower's guard, the first of the tall ones the player meets
```
a very tall slender robed alien seen from directly above, long flowing ivory robes with worn gold embroidery spreading behind it, a smooth pale elongated head with one dark hollow eye, holding a huge curved harvest scythe made of pale gold with a glowing white blade sweeping across the front, serene and frightening
```

**The mooring** (`anchor.png`), green background, top-down, symmetrical
```
an alien mooring clamp seen from directly above, three thick ivory and bronze claws gripping the floor at even angles, a round pale gold housing in the middle with a bright warm white glass core, worn engraved rings, symmetrical
```

**Pictures for the story screens** (16:9, no green, no text, with the story-screen style):

`m_visitors.png`, *The visitors*
```
three small explorers with backpacks seen from behind, walking away into a dark tunnel, each holding up a glowing lamp, on the left a woman with red hair sits alone by the wall and watches them go, a small lamp in her lap, simple human brushwork, painted on a red Martian temple wall, ochre, deep blue and gold, no gods, no crowns, no halos, no temple figures
```
`e4_vega.png`, Vega Rask's note
```
close-up of one folded handwritten paper note lying on the lid of a military supply crate, held down by an old signal flare, the pale note fills the middle of the picture, thick red dust on the crate, dark Martian temple room blurred behind, one lamp beam falling on the note
```
`e4_rec1.png`, Saarinen's recording
```
an old scuffed field recorder with a small glowing red light standing on a stone ledge beside a humming ancient machine that gives off soft cyan light, a tin cup and a blanket next to it, lonely and warm
```
`e4_rec2.png`, the last recording
```
a hand with paint on the fingers resting on an old field recorder, small clay bowls of ochre and blue paint beside it, a half-finished mural out of focus behind, soft lamp light, intimate and sad
```
`e4_order.png`, the Sowers' digging order
```
a tall thin slab of polished ivory hanging in the air in a dug-out tunnel, covered in flowing golden light symbols, a colossal digging beam burning down through the rock behind it, dust and glowing embers
```

## New ships in space (green background)
Seen from directly above, **nose toward the top of the image**, square, flat green background (#00FF00). Put this first in every prompt:
```
Top-down game sprite of a spaceship, seen exactly from directly above, nose pointing toward the top of the image, centered with margin, semi-realistic digital painting, detailed, isolated on a perfectly flat solid pure green background (#00FF00), no shadow, no glow, no text,
```

**A Sower** (`sower.png`), tall image, about 1:2. The big one: it looks like the ships in your mural *The flight*, but older and paler
```
a very long slender ancient alien ship, pale ivory and worn gold hull like old bone, a needle-thin bow ending in a single bright white lamp at the very tip, swept curved fins at the stern like a reed boat, fine engraved lines along the hull, no windows, serene and menacing, symmetrical
```

**Vael's ship** (`exile.png`)
```
a small alien court vessel stripped of its rank, black angular armoured hull with thin gold trim, the gold emblems scratched off with deep gouges, one damaged wing, exposed cables, a small pale blue cockpit light, dignified but battered
```

**Lantern** (`lantern.png`), small in the game, so keep the shape simple
```
a small alien drone shaped like an old lantern, a hexagonal dark bronze frame around a big warm white glass core, short curved hooks at the corners, simple bold silhouette
```

**Harvester drone** (`drone.png`), the most common enemy in the game, tiny on screen: one bold shape
```
a small biomechanical alien attack drone, dart-shaped dark purple and black chitin body, two short forward-curved blades, one glowing magenta eye at the front, simple bold silhouette
```

**Harvester mite** (`mite.png`), even smaller
```
a tiny biomechanical alien shard creature, arrowhead-shaped black and purple shell, a single glowing magenta slit along the middle, very simple bold silhouette
```

**Cargo drone** (`cargo.png`)
```
a small unmanned human cargo hauler, boxy white and grey frame carrying two orange containers, four small round engines, practical and worn
```

**Earth fighter** (`fighter.png`)
```
a small unmanned human escort fighter, compact white and grey hull with teal stripes, short swept wings, twin guns, simple bold silhouette
```

**Page to pick up** (`item_note.png`), lies on the floor in the expeditions
```
a crumpled handwritten notebook page seen from directly above, cream paper with faint illegible lines, a torn corner, a small dark stain
```

**MIMER** (`mimer.png`), portrait 5:6, **no green background**. Delivered: used in the expeditions. In the space rounds MIMER is still the animated eye drawn in code
```
Portrait of a friendly ship AI shown on a dark cockpit screen: a glowing cyan circular eye made of thin concentric rings and fine light particles, a hint of a warm smile in the curve of the lines, dark blue background, cinematic, no text
```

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

*Until it arrives, the game draws a simple placeholder icon. The sun lance already uses `item_lance`.*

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

## Story screens: murals, letters and records (all expeditions)
When the lamp finds a mural, or the squad picks up a letter, a log or a Court record, the game pauses and opens it over the screen. Everything found is kept in the journal (pause menu). These screens already work. The text is written in the game, so the images must have **no text or lettering** in them. Until an image arrives, murals show a crop of the old mural and letters show the text on its own.

Save them as `lore/<file>.png`. **Wide, 16:9** (for example 1600 × 900), and **no green background**: these are full pictures, not sprites. Use this style first in every prompt:
```
Wide cinematic illustration, painterly semi-realistic digital painting, moody dramatic lighting, rich detail, no text, no letters, no watermark,
```

### Murals (priority 1): a carved and painted wall seen straight on, lit by a single lamp
**Expedition 1, the gallery**

`m_take.png`, *The taking*
```
an ancient carved and painted stone mural on a red Martian temple wall seen straight on, lit by one warm lamp beam: enormous dark hands reaching down out of a black sky and closing around a golden sun, below them rows of small kneeling people with their faces turned up, nobody running, faded ochre, gold leaf and soot black, cracks and chipped paint
```

`m_light.png`, *The bright circle*
```
an ancient carved and painted stone mural on a red Martian temple wall seen straight on, lit by one lamp: a large circle of gold leaf worn down to bare stone in the middle where hands have touched it, small figures around it carrying light away in bowls, one bowl each, walking toward a dark door in the ground
```

**Expedition 2, the Vault**

`m_sowing.png`, *The sowing*
```
an ancient carved and painted stone mural seen straight on, lit by one lamp: very tall thin robed figures walking across an empty barren world, scattering glowing seeds from their sleeves, where the seeds land small human figures stand up out of the dirt, the tall figures never look down, ochre, pale gold and deep blue paint, cracked
```

`m_harvest.png`, *The harvest*
```
an ancient carved and painted stone mural seen straight on, lit by one lamp: the same very tall robed figures holding long curved sickle blades against a sun, cutting light from it in strips that flow into the blades, small human figures standing in a field below with faces up and mouths open, unsettling, ochre and gold paint, cracked stone
```

`m_flee.png`, *The flight*
```
an ancient carved and painted stone mural seen straight on, lit by one lamp: long slender ships rising out of a burning stone city, a small lamp at every prow, one ship left behind on the ground, dark, with its door open, fire painted in red ochre, ships in pale gold
```

`m_children.png`, *The children*
```
an ancient carved and painted stone mural seen straight on, lit by one lamp: a blue planet painted with shimmering crushed stone, two enormous gentle hands holding small human figures out toward it as if setting down something fragile, a small carved sign below the scene, tender and sad
```

**Triton (Expedition 3), Court reliefs**

`m_bench.png`, *The Bench*
```
an alien relief carved in dark grey stone inlaid with gold, set into an ice cave wall and seen straight on, frost on the edges: seven tall robed judges in a row with smooth eyeless faces, each holding an open ledger, below them small round planets hanging on chains like fruit, one chain cut, cold blue light
```

`m_compact.png`, *The Compact*
```
an alien relief carved in dark grey stone inlaid with gold, set into an ice cave wall and seen straight on: a long table made of light, on one side very tall thin robed sowers, on the other side eyeless robed judges, between them a single long scroll, cold blue light and frost
```

### Letters, logs and records (priority 2): a still image shown above the text
`e1_r1.png`, Dr. Ekdahl's field log
```
a cracked rugged field datapad lying in red Martian dust beside an outstretched gloved hand, its screen glowing faint cyan, a helmet lamp still burning nearby, dark temple floor, close-up
```

`e1_r2.png`, the torn page
```
a torn page from a paper notebook on a dark stone floor, blood-smeared fingerprints, scattered spare lamp batteries, a broken crate in the background, harsh torch light
```

`e1_r3.png`, Aino's note on the tent
```
a handwritten note pinned to the canvas of a battered expedition tent with a knife, a field camp in a dark Martian temple hall behind it, a lantern hanging from the tent pole
```

`e2_r1.png`, Dr. Haddad's field log
```
a field datapad and an empty shotgun lying in a dark alien tunnel lined with ribbed organic walls, two spent shells beside it, faint pink glow from deeper in the tunnel
```

`e2_r2.png`, the coffin lid
```
an ancient stone coffin lid in a burial chamber, old carved signs along the edge and new rough letters scratched into it with a knife, a dead torch beside it, dust and silence
```

`e3_record.png`, Court record, courier nine
```
a glowing holographic alien court document hovering above a cracked ivory and gold courier capsule on blue ice, lines of golden light symbols, frost in the air, cold blue cave
```

`e3_pilot.png`, the flight recorder
```
an alien flight recorder, a small gold and black cube half buried in blue ice inside a crashed capsule, a single pulsing gold light, wreckage and frost around it
```

`e3_cell.png`, scratches on a cell wall
```
a narrow alien prison cell carved from dark stone and ice, uneven scratches cut deep into the wall by something blunt, an empty shackle on the floor, cold light from the corridor
```

`e3_docket.png`, Docket: Sowing Seven
```
a vast dark alien archive hall, endless walls of small glowing slots in gold and cyan, one huge holographic page floating in the middle showing a small blue planet, Earth, with golden symbols around it, ominous and quiet
```

## New for Expedition 3: Triton (December 2026)
Triton now runs on the new expedition engine. Everything below is drawn in code until your image arrives: the Court's own troops, the ice crystals, the courier pod and the archive. Use the shared top-down style and the green background further down. Send them as PNG with the file names below. The floor and walls are the Mars tiles tinted blue, so no new tiles are needed.

| Priority | File | What it is | Where it is seen |
|---|---|---|---|
| 1 | `usher.png` | Usher, the Court's fast melee trooper | everywhere, the common enemy on Triton |
| 1 | `notary.png` | Notary, ranged Court clerk with a floating ledger | armoury, archive hold-out |
| 1 | `marshal.png` | Marshal, heavy Court soldier with a tower shield in front | beacon spire, crash site |
| 1 | `archivist.png` | the Archivist, the boss | the frost court |
| 1 | `beacon.png` | Court beacon that calls Ushers | crash site, beacon spire |
| 2 | `prop_prism.png` | big light crystal that splits the lamp into beams | prism cave (2), frost court (1) |
| 2 | `prop_ice.png` | cluster of ice crystals, cover | every room |
| 2 | `prop_pod.png` | the crashed courier pod, tall | crash site |
| 2 | `prop_stack.png` | a Court record stack | the archive, holding cells |
| 3 | `prop_shard.png` | small ice shards | scattered |
| 3 | `item_core.png` | the courier core | next to the pod |
| 3 | `item_seal.png` | the Archivist's seal | holding cells or armoury |
| 3 | `item_cryo.png` | the frost projector | the armoury |
| 3 | `vent_court.png` | Court drop hatch in the wall | where waves come out |

**Usher** (`usher.png`)
```
a slender robed alien court guard seen from above, long hooded cloak of pale slate grey with dark folds, a polished gold collar ring around the shoulders, a smooth dark helmet with one narrow glowing pale-gold visor slit at the front, two thin arms holding a short gold-tipped staff along the body, elegant and cold, like a bailiff of a cosmic court
```

**Notary** (`notary.png`)
```
a robed alien court scribe seen from above, wide heavy robes of pale slate grey with a gold sash, a smooth dark helmet with a glowing pale-gold visor, a flat stone tablet floating just in front of it covered in thin glowing cyan glyph lines, its hands raised toward the tablet
```

**Marshal** (`marshal.png`)
```
a heavily armoured alien court soldier seen from above, bulky grey plate armour with gold trim, a huge curved gold tower shield held in front covering the whole front half like a crescent, a carved emblem on the shield, a dark helmet with a glowing pale-gold visor behind the shield
```
*Tip:* like the ram, the shield is the point: bullets bounce off it from the front, so it must read clearly as one big gold crescent at the top of the image.

**The Archivist** (`archivist.png`)
```
a towering alien court archivist seen from above, a wide hexagonal robe of dark slate and gold, a pale smooth mask-like face with a glowing gold visor slit, four heavy floating ledgers orbiting it at the corners, each with glowing cyan text, a thin gold halo ring around the whole body, regal and ancient
```

**Beacon** (`beacon.png`)
```
an alien court signal beacon seen from directly above, an octagonal dark stone and metal base with a gold rim, four short fins pointing outwards, a bright glowing gold-white orb in the middle, engraved rings around the orb, symmetrical
```

**Light crystal** (`prop_prism.png`)
```
a single huge octagonal ice crystal seen from directly above, clear pale blue ice with sharp facets radiating from a brilliant white core, thin white edge highlights, translucent, symmetrical, like a giant gemstone lens
```

**Ice cluster** (`prop_ice.png`)
```
one single cluster of six long straight quartz-like ice crystals pointing outwards from one point, seen from directly above, hexagonal prisms with flat cut facets and sharp tips, clear pale blue to white, white edge highlights, not a flower, no leaves, no petals
```

**Courier pod** (`prop_pod.png`), tall image, about 1:2
```
a wrecked alien courier capsule seen from directly above, a wide jagged black crack torn open along the hull, bright glowing cyan core inside the crack, black scorch marks and burnt metal around it, long smooth rounded ivory-white hull with three gold bands across it, frost on the hull
```

**Record stack** (`prop_stack.png`), wide image, about 3:2
```
a low alien archive cabinet seen from directly above, dark slate stone block with a gold frame, rows of small square glowing slots in cyan and pale gold, ancient and orderly
```

**Small shards** (`prop_shard.png`)
```
three small jagged ice shards seen from above, pale blue, translucent, sharp
```

**Courier core** (`item_core.png`)
```
a small glowing cube of pale blue crystal seen from above, gold corner caps, bright white light inside
```

**Archivist's seal** (`item_seal.png`)
```
a heavy solid polished gold medallion seen from directly above, all gold metal, thick raised rim, two engraved concentric rings, three short straight lines engraved in the middle, worn and ancient
```

**Frost projector** (`item_cryo.png`), tall image like the other guns
```
a sci-fi alien frost thrower seen from above, long dark grey body with a gold grip, two pale blue coolant tanks on the sides, a frosted nozzle at the top, frost crystals on the barrel
```

**Court drop hatch** (`vent_court.png`)
```
an alien hatch set into an ice wall seen from above, oval opening of dark metal with a gold rim and three gold bars across it, frost around the edges
```

### Chapter 2 squad portraits (5:6)
The great-grandchildren of the Mars squad. Until there is a portrait they show initials. Use the shared portrait style at the bottom of this file. Save as `portratt/<name>.png`.

**Kade Osei** (`kade.png`), soldier
```
a Ghanaian man in his early 30s, great-grandson of a veteran soldier, broad shoulders, short black hair with a fade, calm confident eyes, dark green and grey armour with a worn heavy machine gun strap, a family dog tag around his neck
```

**Mira Sato** (`mira.png`), technician
```
a Japanese woman in her late 20s, sharp focused eyes, black hair in a short asymmetric cut with one pink streak, purple and grey tech armour with glowing pink circuit lines, a small holographic visor over one eye
```

**Ruth Hale** (`ruth.png`), medic
```
an English woman in her early 30s, warm but tired eyes, light blond hair pulled back, white and grey medical armour with a cyan cross, a small scar on her chin
```

**Ivo Volkova** (`ivo.png`), sniper
```
a Russian man in his late 20s, lean face, pale grey eyes, dark hair under a grey hood, dark grey camouflage armour, a long rifle scope over his shoulder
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
