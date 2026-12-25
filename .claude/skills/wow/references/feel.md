# The feeling

## The shape of a round

A round should breathe: calm, build-up, storm, relief. Silence and space are part of it.

| Beat | What happens |
|---|---|
| Opening | The camera starts wide on Earth and glides down to the ship. The round's name fades in and out. About three seconds, and the player can already fly |
| First contact | An empty sky for almost four seconds. The gate's heart beats faster and faster, light swells from its direction, and then they are there. The Court knocks three times instead and lets the silence do the rest |
| Middle | One thing worth leaving Earth for: a comet, a wreck, an elite, a convoy |
| Peak | Music opens up fully. The biggest wave has a shape: a wall, a spiral, a pincer |
| Last kill | Time slows, sound drops away, a slow zoom, then one big release |
| Relief | The Ring of Twelve lights one more lamp. One line about what comes next |

## Chain of light

Kills close together build a chain. While it lasts:

- each crystal picked up plays the next note of a rising scale
- the engine trail grows longer and hotter
- steps at 10, 25, 50 and 100 give a few sparks, a sound and a little solar charge

Nothing about it is written on the screen. The owner tried a ring, a number and words (SPARK, FLAME) around the ship and found that they took over without adding anything. Keep the space around the ship free.

When the chain breaks, the notes fall quietly. Never punish, only celebrate.

## Camera

- Closer than feels safe when things are slow, wider when the hero is fast or a boss is near.
- It leans the way the ship is flying.
- Kicks are short: under a tenth of a second for small things, a third for a boss.
- Hit-stop only for elites, bosses and big ships. On every kill it becomes stutter.

## Sound

- Music follows danger: muffled while menus and dialogue are open, full when the storm peaks, almost nothing before the Mother.
- Big explosions duck the music for half a second.
- When Earth is low, a heartbeat under everything.
- Repeated sounds vary in pitch, or they become a machine.

## One more round

- **Before:** the player always knows the name of the next round and one odd thing about it.
- **After a win:** what it gave, and what it unlocked or how close the next unlock is.
- **After a loss:** no blame. Show the ring with the lamps they lit, the best moment of the run in one line, and the two things that were nearly within reach. The button to go again is the biggest thing on the screen and answers at once.
- **Between runs:** the title screen changes with what the player has done.
- **Closing the game costs at most the round being played.** Every chapter keeps its own run, with what was built, and a finished expedition counts even if the results were never read. The title screen says where each run stands. A player who loses an evening to a closed tab does not come back.
- **The dead are remembered by name**, in the next round and on the wall, with the right face and the right place. Never a line that could be about anybody.

## Things to chase

A comet crosses the map now and then. Fly in its tail and it leaves a trail of crystals. It leads away from Earth on purpose: it is a choice, it is beautiful, and it is over in fifteen seconds.

## How it is built

Everything lives in one block in the main game, right before the comment "Expedition: a squad on foot": data first (`CHAPTERS`, `ROUNDS`, `TRIPS`, `LAMPS`, `CHAIN`, `SOWN`), then methods on `Sim`, then new sounds on `Sound`.

| Want to | Use |
|---|---|
| Name a round | `ROUNDS[chapter][round - 1] = [name, line, teaser, goal]` |
| Let somebody speak while the game runs | `hail('key', ['who', 'text'], ...)`. Said once per run, never pauses. Story keys are listed in `hail` and jump the queue |
| React to where the player flies or how it goes | add a line in `notice` |
| Remember something for the end screen | `moment(score, text)`: only the highest score is kept |
| Mark a reward | `kindle` shows the pattern: word, two thin rings (`'halo'`), sparks, sound, solar charge |
| Warn that something is coming | `BEATS` and `firstContact` for the start of a round. `this.gk = 1` makes the gate, and its mark at the edge of the screen, swell once; `Sound.gate(n)` and `Sound.knock(n)` are the heart and the gavel |
| Move the camera | `lens()` for how close, `op` for the opening move, `fin` for the last kill. The film ending is in `cam` under `won` and `over` |
| Change the mood of the music | `danger` (0 to 1) opens the filter in `Music.tone()`, `Music.dip(level, seconds)` ducks it |
| Change Earth | `lampNow()` for the lamps, `burnNow()` for soot and fire |
| Show a painting while people talk, or change a chapter's opening film | `SCENES` and `FILMS`, see `story.md` |

New sounds are in C minor, like the fight music. Measure them against the old ones before you trust them: `pickup` peaks at about 0.055, a big explosion at 0.45.

What was hard to get right: rings must be thin or they look like bubbles, words over the ship must be gone in a second, and nothing may talk while the round card is up.

## Checks

- `node tests/feel.js` covers the rules above: names, chain, comet, last kill, radio, the star, the lost screen. `node tests/film.js` covers the films and the paintings.

- Turn the sound off: is it still clear what happened? Turn the picture off: the same.
- Watch only the ship for one minute. Is flying itself nice?
- The bots cannot feel anything. Ask the owner, and ask about one thing at a time.
