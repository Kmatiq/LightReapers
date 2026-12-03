# Lightreapers: The Gate on Mars

Something has woken deep beneath the Tharsis volcano on Mars. Fly the Sunsmith, the only ship in the solar system that can shoot, and hold out for twelve rounds while the gate pours out the Harvesters. Between rounds, send a squad down into the dark ruins under Mars to find out what the Martians left behind.

**[Play it in your browser](https://kmatiq.github.io/galaxydefence/)**. It runs on desktop and on phones, with no install.

![The title screen](docs/screens/title.jpg)

## The game

- **Space defence roguelite.** Twelve short, intense rounds. The Sunsmith fires on its own while you steer, charge the Sunbeam near the Sun and pick upgrades as you level up. Weapons evolve and fuse into stronger forms.
- **Build between rounds.** Time stops after each round. Build defence stations around Earth, mines and solar farms on the planets, and a space station with fighters.
- **Two expeditions.** Lead Captain Rask and two recruits through pitch-black ruins with a flashlight. Light up murals, collect Martian signs, decode the inscriptions and make it out before the dropship leaves.
- **People die.** Anyone who falls bleeds out unless the squad lifts them up in time. The fallen are remembered on the memorial wall, and new recruits take their place.
- **A choice that matters.** What you decide in the vault changes how the chapter ends.

![The intro](docs/screens/intro.jpg)
![A late round in space](docs/screens/battle.jpg)
![The guardian's hall in the second expedition](docs/screens/expedition.jpg)

## Controls

| | Desktop | Phone |
|---|---|---|
| Fly or walk | W A S D | Left thumb |
| Sunbeam | Hold Q, aim with the mouse | Hold the beam button and drag |
| Solar Flare | E | Ring button |
| Boost | Space | Arrow button |
| Expedition: aim the lamp | Mouse | Right thumb |
| Expedition: flare, medkit, hold position | E, H, F | Buttons |

## How it is made

The whole game is a single HTML file, [`concept/galaxy-defence-koncept.html`](concept/galaxy-defence-koncept.html), using Canvas 2D and Web Audio with no build step and no libraries. The intro music is synthesized live in the browser. Painted art lives next to it in `concept/` (`exp/`, `torn/`, `skepp/`, `portratt/`, `intro/`), and the sound effects in `ljud/`.

Every push to `main` rebuilds the playable page through [GitHub Actions](.github/workflows/pages.yml).

Art was generated with Gemini, sound effects with ElevenLabs, and the game was built with Claude Code.
