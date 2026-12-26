# Lightreapers: The Gate on Mars – sound and music prompts

Prompts for every sound in the game, ready to paste into a sound generator. When the files are done, send them to me and I build them in.

---

## Status (December 2026)
- **In the game:** `mother`, `nova`, `dash`, `shield`, `zap`, `hurt`.
- **Make again:** `boom` and `bigboom`. The first version sounded wrong. Aim for something short and punchy, for example: *short punchy sci-fi explosion, quick bright blast, small debris crackle, under one second, no long rumble*.
- **Voices:** every line is spoken, see `tools/voices/README.md`. The expeditions now use the recorded guns and larva sounds, and `ruiner` as walking music.
- **Effects:** 26 new ones are in the game, both in space and in the expeditions.
- **Music:** 8 new pieces: title, chapter 2 and 3 battles, Mars, Triton, The Singing Seal, victory and defeat. The prompts for both are in `tools/sounds/sounds.json`, made by `tools/sounds/make.py`.
- **Everything else** below still uses the built-in synth sound.
- **New sounds** for the weapons, buildings and expedition features added since this file was written are in section 9 at the end.

## Tools
- **Sound effects:** an AI sound-effect generator, for example ElevenLabs Sound Effects, where you describe the sound in text. Free packs also work, for example Kenney.nl (CC0) or freesound.org (filter on CC0).
- **Music:** an AI music generator, for example Suno or Udio. Choose **instrumental** (no vocals).
- **License:** if you plan to sell the game, check that your plan with the tool allows commercial use.

## Shared style
Put this at the end of every **effect** prompt:
```
sci-fi video game sound effect, clean, punchy, no music, no voice, no background noise, mono
```
Put this at the end of every **music** prompt:
```
instrumental video game soundtrack, no vocals, cinematic sci-fi, high quality mix
```

## Tips
- **Variants:** make 2–3 versions of the sounds that play often (marked **×3**). The game alternates between them, so repeated shots don't sound like a machine gun of the same file. Name them `shot_1`, `shot_2`, `shot_3`.
- **Length:** keep effects short. The game uses the start of the sound, so cut silence at the beginning.
- **Feel:** space should feel big and warm. The ruins should feel dry, close and frightening.

---

## How to send the files

| | Effects | Music |
|---|---|---|
| **Format** | `.mp3` or `.ogg` (`.wav` also works, I convert it) | `.mp3` or `.ogg` |
| **Length** | 0.1–3 s (see each sound) | 1–3 min, made to loop |
| **Channels** | mono is fine | stereo |
| **Names** | exactly the file names below | exactly the file names below |

- **Send** them here in the chat, a few at a time or all at once. If the chat won't accept audio files, put them in a zip file or a folder in the repo (`concept/ljud/`) and tell me.
- **Wrong names don't matter.** If a name is off, just tell me which file is which.
- **I handle the rest:** I trim silence, balance the volume, compress the files so the game loads fast, and build in variants, volume mix and music that changes with the situation.

---

## 1. Space: the hero (Sunsmith)

| File | Length | Prompt |
|---|---|---|
| `shot` **×3** | 0.15 s | short bright energy pulse blaster shot from a small spaceship, crisp laser zap |
| `hit` **×3** | 0.1 s | small energy bolt hitting a metal hull, tiny sparky impact |
| `missile` | 0.5 s | small homing missile launch, quick whoosh with a short rocket hiss |
| `zap` | 0.4 s | chain lightning arc jumping between targets, electric crackle |
| `beam` | 1.8 s | powerful solar laser beam firing, rising hum and roaring energy stream, then fading |
| `nova` | 1 s | expanding ring of fire shockwave, deep whoomp followed by a rushing blast |
| `dash` | 0.3 s | fast spaceship afterburner dash, short whoosh |
| `shield` | 0.2 s | energy shield absorbing a hit, soft resonant ping |
| `hurt` | 0.4 s | spaceship hull taking heavy damage, metallic crunch with alarm beep |

## 2. Space: enemies and explosions

| File | Length | Prompt |
|---|---|---|
| `boom` **×3** | 0.6 s | small spaceship exploding, punchy blast with debris crackle |
| `bigboom` **×2** | 2 s | large starship exploding, deep heavy explosion with long rumbling tail and metal debris |
| `eshot` **×2** | 0.2 s | alien energy weapon firing, organic wet pulse with a buzzing tone |
| `charge` | 0.8 s | alien ship charging up before ramming, rising buzzing whine |
| `earth` | 0.6 s | planet surface struck by energy fire from orbit, deep distant thud and rumble |
| `devourer` | 2.5 s | huge alien creature ship roaring in space, deep monstrous groan, low and menacing |
| `mother` | 3 s | colossal alien mothership arriving, vast ominous drone with distorted metallic voice-like hum, terrifying |
| `gate` | 3 s, loop | alien wormhole gate humming, swirling low-frequency energy drone, seamless loop |
| `rift` | 1.5 s | space tearing open, cracking distortion followed by a sucking whoosh |

## 3. Space: pickups and building

| File | Length | Prompt |
|---|---|---|
| `pickup` **×3** | 0.1 s | tiny crystal pickup, soft bright glassy tick |
| `coin` | 0.3 s | collecting scrap metal and resources, short pleasant metallic chime |
| `level` | 0.8 s | level up, uplifting rising sparkle arpeggio with a warm shimmer |
| `build` | 0.6 s | construction completed on a space station, mechanical clunk and confirming beep |
| `chest` | 1 s | opening a glowing alien treasure container, magical crystalline burst |

## 4. Interface and alerts

| File | Length | Prompt |
|---|---|---|
| `ui` | 0.08 s | soft futuristic interface click, subtle and clean |
| `ui_back` | 0.1 s | futuristic interface cancel click, slightly lower tone |
| `card` | 0.3 s | holographic card appearing, light swoosh with a soft shimmer |
| `alarm` | 1.5 s | spaceship red alert alarm, two-tone warning siren, short |
| `warn` | 0.8 s | ominous warning stinger, low brass-like synth hit |
| `blip` | 0.04 s | very short soft typing blip for dialogue text, gentle and quiet |
| `radio` | 0.5 s | radio transmission starting, short static burst and click |
| `power` | 1.2 s | power failure on a space station, electric hum dying down with a clunk |

## 5. Expedition: the squad on Mars

| File | Length | Prompt |
|---|---|---|
| `carbine` **×3** | 0.2 s | compact futuristic carbine firing a single shot inside a stone tunnel, sharp with a short echo |
| `mg` **×3** | 0.12 s | heavy machine gun single shot, deep punchy bang, indoor |
| `smg` **×3** | 0.1 s | small submachine gun shot, light snappy pop |
| `pistol` **×2** | 0.2 s | futuristic pistol shot, clean crack |
| `sniper` **×2** | 0.8 s | powerful sniper rifle shot in a stone hall, loud crack with a long echo |
| `shotgun` **×2** | 0.6 s | shotgun blast in a stone ruin, heavy boom followed by a pump-action rack |
| `lance` | 2 s, loop | ancient alien sunlight beam weapon firing, warm humming energy with a choir-like shimmer, seamless loop |
| `overheat` | 1 s | energy weapon overheating, hissing steam and a warning beep |
| `shock` | 0.4 s | electric shock arc jumping between targets, sharp crackle |
| `flare` | 1.5 s | emergency flare being ignited and thrown, scratch, pop and fizzling burn |
| `flare_loop` | 3 s, loop | burning road flare, steady crackling fizz, seamless loop |
| `step` **×3** | 0.2 s | boot footstep on dusty stone floor |
| `medkit` | 0.8 s | medical injector hiss with a soft healing chime |
| `down` | 0.8 s | soldier falling to the ground, armor thud and a pained grunt |
| `pickup_item` | 0.4 s | picking up a heavy object, satisfying metallic click |
| `glyph` | 1 s | discovering an ancient inscription, mysterious soft glowing chime with a reverb tail |
| `door` | 2 s | massive ancient stone door sliding open, grinding rumble with a mechanical thunk |
| `door_locked` | 0.5 s | locked alien door rejecting access, low buzzing denial tone |
| `dropship` | 4 s | military dropship arriving and landing, engines roaring, then settling |

## 6. Expedition: creatures and guardians

| File | Length | Prompt |
|---|---|---|
| `larva` **×3** | 0.6 s | small alien insect larva hissing and clicking, skittering, creepy |
| `larva_die` **×3** | 0.4 s | small alien bug squished, wet crunch with a squeal |
| `skitter` | 2 s | many small insect legs scurrying in the dark inside stone walls, unsettling |
| `spit` **×2** | 0.4 s | alien creature spitting acid, wet gurgling spit |
| `acid` | 1 s | acid sizzling on stone, hissing bubbles |
| `hive` | 3 s, loop | organic alien hive pulsing, wet heartbeat-like throbbing with squelching, seamless loop |
| `hive_die` | 1.5 s | alien hive bursting, wet explosive squelch with a dying shriek |
| `guardian_wake` | 2 s | ancient stone robot awakening, grinding stone, servo whir and a deep electronic tone |
| `guardian_scan` | 1.5 s | robot scanning beam, rising sci-fi scanner sweep |
| `guardian_shot` **×2** | 0.4 s | ancient alien energy cannon firing, deep resonant zap |
| `guardian_die` | 2 s | huge stone robot collapsing, crumbling rocks and dying electrical whine |

## 7. Story moments

| File | Length | Prompt |
|---|---|---|
| `horror` | 6 s | sudden dead silence broken by a deep, slowly swelling alien drone, terrifying, distorted bass, horror sting |
| `mother_voice` | 2 s | distorted inhuman alien voice texture, glitchy, no words, menacing |
| `echo` | 3 s | ancient hologram flickering to life, ethereal shimmer with a soft choir pad |
| `decode_ok` | 1.5 s | ancient puzzle solved, warm resonant chime with a rising mystical tone |
| `decode_fail` | 1 s | ancient mechanism failing, low grinding with a dissonant tone |
| `victory` | 4 s | triumphant short victory sting, orchestral sci-fi brass and strings |
| `defeat` | 4 s | somber defeat sting, low strings fading out, melancholic |

---

## 8. Music
All should be instrumental and easy to loop. Ask the tool for a track that starts and ends at the same energy.

| File | Length | Prompt |
|---|---|---|
| `music_title` | 1–2 min | mysterious and majestic main theme, slow build, deep synth pads, distant choir, a lonely melody about a lost civilization on Mars, hopeful but ominous |
| `music_battle` | 2–3 min | driving energetic space battle music, pulsing synth bass, epic orchestral percussion, fast tempo, heroic and intense |
| `music_battle_hard` | 2–3 min | even more intense space battle music for late waves, heavier drums, urgent strings, rising tension, relentless |
| `music_build` | 1–2 min | calm strategic planning music, warm ambient synth, soft piano, slow tempo, a quiet moment between battles |
| `music_boss` | 2–3 min | massive boss battle music against a giant alien mothership, thundering drums, dark brass, choir chanting, overwhelming |
| `music_expedition` | 2–3 min | dark ambient exploration music inside ancient alien ruins, low drones, distant metallic creaks, sparse eerie tones, tense and lonely |
| `music_expedition_fight` | 1–2 min | tense close-quarters combat music in dark ruins, tribal percussion, low strings, pulsing synth, claustrophobic |
| `music_story` | 1–2 min | emotional reflective music for story dialogue, gentle strings and piano, bittersweet, intimate |
| `music_ending` | 2 min | epic and bittersweet ending theme, the gate closes but something has heard us, swelling orchestra fading into an ominous final chord |

---

## Order of priority
If you want to start small, these make the biggest difference:
1. `shot`, `hit`, `boom`, `bigboom`, `pickup`, `level`, `ui`, `blip`
2. `music_battle`, `music_build`, `music_expedition`
3. The expedition weapons and creatures
4. Everything else

---

## 9. New sounds for features added later

| File | Length | Prompt |
|---|---|---|
| `rail` | 0.6 s | heavy railgun shot from a spaceship, sharp electric crack with a deep metallic thump and a short whine |
| `mine_drop` | 0.3 s | small gravity mine dropped into space, soft metallic clunk with a low hum starting |
| `blackhole` | 2.5 s, loop | small black hole swirling in space, deep sucking low-frequency drone with warped distortion, seamless loop |
| `drone_shot` **×2** | 0.1 s | tiny escort drone laser shot, light high-pitched pew |
| `trail` | 2 s, loop | burning plasma trail behind a spaceship, soft roaring fire hiss, seamless loop |
| `beam_charge` | 1.5 s | solar weapon charging up, rising bright hum that gets higher and stronger |
| `charge_full` | 0.8 s | energy meter fully charged, warm bright chime with a soft shimmer |
| `evolve` | 1.5 s | weapon evolving into a stronger form, powerful rising magical burst with a deep impact at the end |
| `tesla` | 0.5 s | tesla tower discharging lightning, loud electric zap with crackling arcs |
| `cannon` | 1.5 s | giant orbital cannon firing from a planet, massive deep boom with a long rolling echo |
| `bomber` | 1 s | small bomber spacecraft diving and dropping a bomb, quick engine whoosh then a thud |
| `rock` | 0.8 s | huge boulder thrown through space, heavy whooshing rumble |
| `cargo_lost` | 0.8 s | small cargo drone destroyed, short crunchy explosion with a falling electronic beep |
| `forge_buy` | 0.8 s | buying a permanent upgrade, satisfying heavy forge hammer strike with a bright magical shimmer |
| `banish` | 0.6 s | card being banished, quick dark whoosh fading away |
| `lunge_warn` | 0.5 s | alien insect larva about to pounce, sharp rising hiss and clicking |
| `spit_charge` | 0.6 s | alien creature inhaling before spitting acid, wet gurgling build-up |
| `squad_hold` | 0.4 s | soldier giving a short radio order, quick static click and beep, no words |

