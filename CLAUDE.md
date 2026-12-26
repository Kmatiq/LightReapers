# Lightreapers: The Gate on Mars

Browser game: a space defence roguelite with squad expeditions. Plain HTML, JavaScript and Canvas 2D, with no build step, dependencies or package.json.

Live: https://kmatiq.github.io/LightReapers/ (the game) and `/prototyp.html` (the expedition engine on its own).

The goal is a wow game: fun, beautiful, intriguing, hard to put down. Use the skill `.claude/skills/wow` for any work on how the game looks, sounds, reads or feels. It holds the art direction, the story thread and what is left to do.

## Working with the owner

- Reply in the language of the owner's latest message (English or Swedish).
- The owner makes the art. When something new needs an image, draw a placeholder in code and add a prompt to `concept/expedition-art-prompts.md`; when an image arrives, take it off the missing list there.
- Bring in fresh ideas rather than recreating existing games. Don't scrape Suno.
- The ElevenLabs key is a network secret that the environment's proxy adds. Never ask for it in chat.

## Writing for the game

- All game text and dialogue is in English, even when the conversation is in Swedish.
- No em dashes in game text or docs.
- Lines should sound like people talking: short, specific, a bit dry. The owner has sent back lines that felt AI-written. Read nearby lines in `concept/dialogue-full-game.md` for each character's voice first.
- Vael has no pronouns. Use the name.
- Don't explain controls or read the objective aloud in dialogue; the owner finds it breaks the mood. In space use `hail` for remarks that must not stop the game. In expeditions use `quip` for shouts that recur, `bark` for one-off remarks and `tip` for controls, never a repeated `say`.
- A note and a spoken line must not say the same thing. Let the note hold the clue.
- Lines must agree with how the game plays. Example: the squad's lamp does not scare or hurt enemies, but light focused through a crystal burns them.

## Git and publishing

- Commit messages are in Swedish.
- Work on the session's branch, then push to `main` as well. The owner has approved pushing to `main`, and every push there publishes the game through `.github/workflows/pages.yml`, so run the checks below first.
- No pull requests unless asked. No force-pushing.
- The workflow copies a fixed list of asset folders. A new folder under `concept/` must be added there or its files give 404 on the live site.

## Where things are

| Path | What |
|---|---|
| `concept/galaxy-defence-koncept.html` | The main game: space rounds, building, chapters, saves |
| `concept/prototyp-expedition.html` | The expedition engine, all four missions |
| `concept/storyn.md`, `concept/chapter3-story.md` | The story; the second covers the end of chapter 2 onward, including parts not built yet |
| `concept/dialogue-full-game.md` | All dialogue with triggers. Update it when lines change |
| `concept/expedition-art-prompts.md` | Missing images and their prompts. Also `turret-art-prompts.md`, `sound-prompts.md` |
| `concept/exp`, `skepp`, `torn`, `portratt`, `lore` | Art: expeditions, ships, turrets, portraits, story screens |
| `concept/himmel` | Skies, planets, the Sun, fire, the gate: painted by the scripts in `tools`, not by hand. Credits in `CREDITS.txt` |
| `concept/musik`, `ljud`, `vo`, `intro` | Music, sound effects, voices, the opening films |
| `tools` | Python scripts (numpy, scipy, OpenCV, PIL) that paint `concept/himmel` and the film pictures `concept/intro/c*_*.webp` |
| `tests` | Bots, map checks and story checks |

Both HTML files are fragments without `<html>` or `<body>`; the workflow wraps them. Search by function name instead of reading them whole: they are large, with very long lines.

## How the two files fit together

- The game opens the expedition in an iframe with URL parameters (`startNewExp`). The expedition reads them through `EMB` and answers with a `lr-exp-end` message, handled by `endNewExp`. A new value has to be added on both sides.
- Missions: 1 The Landing, 2 The Vault, 3 Triton, 4 The Singing Seal. Missions 3 and 4 use the chapter 2 crew; `CH2` and `ALIAS` map their names to the original kits.
- Maps are random (`genMap`). Anything new in a room must stay reachable and clear of doors, vents and props.
- Murals: the squad comments, then the player stands in a circle with no enemies near, and only then the picture opens (`openLore`). They must not open from afar or stick out into hallways.
- The expedition frame must stay inside `#stage`, or it is invisible in fullscreen.
- In the expeditions the scene is painted at full strength and one small light picture is multiplied over it (`drawLight`). A new light source goes in there, not as a glow on the floor. The landing sites are pictures from `tools/mark.py`; `SUN` must match in both. `references/look.md` in the skill lists the drawing order.
- The Feedback button (`Feed`) saves the last five seconds, the state and a note as one picture on the player's device. When the owner sends such pictures, the map number in them can be replayed with `window.__seed`.
- What happens between the shots (round names, the chain, the comet, radio lines, the last kill, the end screen, Earth's lamps) is one block in the main game, right before the comment "Expedition: a squad on foot". `references/feel.md` in the skill says which function to use for what. A new round needs a name, a line and a teaser in `ROUNDS`.
- Films and scenes: each chapter opens with a film (`FILMS`, `playIntro`, `withFilm`) the first time it is started. A line of dialogue can carry a painting that fills the screen behind it: `say(who, text, { pic })`, or a row in `SCENES` for the talk at the start of a round. The pictures `c*_*.webp` in `concept/intro` are made by `tools/film.py`; the owner may paint over them under the same names.
- Recorded voices: `concept/vo/<hash>.mp3`, named by `voHash` of `en|<line>` and listed in `VO_KEYS`. A changed line needs a new recording and a new name, or it goes silent. In a film a shot with `cues` plays its line and shows each sentence at the second given. `tests/voice.js` checks the names.
- The crew's voices: every line in talks, radio and expeditions is spoken, from `vo/<hash>.mp3` by `vo/player.js`. The name comes from the speaker and the words, so a changed or new line is silent until it is recorded: see `tools/voices/README.md`.
- The title screen is the `Title` object in the main game: one painted night Earth (`tools/titel.py`) with a sunrise, ships and a wave that puts the lamps out drawn on top. The stage fills the whole window; everything else on the page lies below it. The big button does the next sensible thing (`nextStep`).
- "Choose a mission" on the title screen (`openPick`, `playExp`, `playRound`) starts any expedition or round. Those games have `noSave` and never touch the saved run. A new expedition or chapter goes into `PK_EX` / `PK_CH`, and new story flags into `freshGame`.
- Runs are saved between rounds, one per chapter (`saveRun`, `loadRun`), also when the page is hidden (`keepRun`) and as soon as an expedition ends. A new field that must last from round to round goes into `saveRun` and `loadRun`, or for chapters 2 and 3 into `CARRY` (the run) or `HELD` (each world). `tests/save.js` compares everything before and after and names what was forgotten.
- The test buttons under the game ("Test mode") are older shortcuts that the tests still use.

## Adding art

- WebP with a transparent background. The owner's images usually come on green, with the nose up.
- Ships in space (`skepp/`): rotate so the nose points right (+x). The pixel size sets the size in the game, 6 px per unit (`SC`), so resize before saving. Load with `useArt(key, src, rim)`.
- Expedition art (`exp/`): add the file to `SRC`. The size comes from the code, not from the image.
- Story screens (`lore/<id>.webp`, 16:9): add the id to `LORE_ART`. The text is in `LORE`. Ids starting with `m_` are also drawn on the wall as murals.

## Checks before pushing

Run `node tests/run.js` (about five minutes, so run it in the background; `tests/README.md` lists what each test covers). It wraps the pages the way the workflow does. `window.__P` in the expedition engine exposes state, and `tests/lib.js` adds handles into the main game. Add or update a test when the rules change.

- Both scripts parse, and there are no page errors or 404s.
- After map or mission changes: generate about 30 maps for each affected mission, and check that every room, objective and item can be reached.
- After expedition changes: play each affected mission from landing to boarding with a bot, and at least one run of the others.
- After changes to the handover: start the expedition from the game, finish it, and check the results screen, for each story variant.
- Look at screenshots of anything visual. `node tests/tour.js` photographs every kind of screen, `SIZE=844x390` does it at phone size.
- Bots can't judge difficulty. Say so, and ask the owner how it feels.
