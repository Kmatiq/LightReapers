# Tests

Needs Node and Playwright (already installed in Claude Code's cloud environment). Nothing here is published with the game.

```
node tests/run.js              everything, four at a time (about five minutes)
node tests/run.js maps bot     only some of them
node tests/bot.js 4 3          one test directly: mission 4, three runs
LINES=1 node tests/wild.js     also prints the dialogue
```

| Test | Checks |
|---|---|
| `maps.js <mission> [count]` | Random maps: every room, objective and item can be reached |
| `bot.js <mission> [runs] [seeds]` | A bot plays a mission from landing to boarding. The Ring of Twelve must wake on the way in missions 2 to 4 |
| `murals.js` | Murals stay out of doorways, and open only when you stand in the circle with no enemies near |
| `feedback.js` | Expeditions in fullscreen, the feedback button, radio pacing, when murals are noticed |
| `feel.js` | Round names and teasers, the empty sky and the gate's heart before the first ships, the chain of light, the comet, the last kill, the radio, the star that goes out in round 7, the end screen, that Earth is not drawn mirrored, and that the marks at the edge of the screen don't cover each other |
| `film.js [films\|scenes]` | The opening films: every picture exists, they play once, can be skipped and watched again. The paintings behind the talk come and go with it. The buttons in the hangar, the Sunforge and the mission menu are in sight |
| `handover.js` | Each expedition started from the game, and what comes back |
| `menu.js [exp\|rounds]` | "Choose a mission": every expedition and round starts from it, the way back works, the saved run stays untouched |
| `save.js` | Saved runs: every chapter has its own, everything that matters comes back after each round, an unanswered choice is asked again, a finished expedition counts even if the browser closes on the results, and the fallen are remembered |
| `voice.js` | The recorded voices in the films: file names fit the words, sentences follow the voice, the picture waits for it, skip and next stop it, and the film works with voices off or the file gone |
| `lines.js [game\|exp]` | The crew's voices: every recording exists, talks and radio are spoken, pausing and closing stop them, sound off means silence, and the talks of every round have a voice. `bot.js` checks the same for each mission |
| `trial.js` | Chapter 2, rounds 10 to 12, and both verdicts |
| `wild.js` | Chapter 3, rounds 1 to 8, played and ignored |

`node tests/tour.js [stops]` is not a test but a photographer: it walks through the game and saves a picture of each kind of screen (`title hangar film2 scene r1 r9 boss build cards c2r8 c3r8 x1` and more, see the list in the file). `DIR=before` picks the folder under `tests/out/`, `SIZE=844x390` gives a phone. Use it before and after every visual change.

Every test also fails on page errors and missing files. Screenshots land in `tests/out/`. The bots cannot die, so nothing here says whether the game is too hard or too easy.
