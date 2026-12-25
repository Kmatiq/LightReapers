# Tests

Needs Node and Playwright (already installed in Claude Code's cloud environment). Nothing here is published with the game.

```
node tests/run.js              everything, four at a time (about two minutes)
node tests/run.js maps bot     only some of them
node tests/bot.js 4 3          one test directly: mission 4, three runs
LINES=1 node tests/wild.js     also prints the dialogue
```

| Test | Checks |
|---|---|
| `maps.js <mission> [count]` | Random maps: every room, objective and item can be reached |
| `bot.js <mission> [runs] [seeds]` | A bot plays a mission from landing to boarding |
| `murals.js` | Murals stay out of doorways, and open only when you stand in the circle with no enemies near |
| `feedback.js` | Expeditions in fullscreen, the feedback button, radio pacing, when murals are noticed |
| `handover.js` | Each expedition started from the game, and what comes back |
| `menu.js [exp\|rounds]` | "Choose a mission": every expedition and round starts from it, the way back works, the saved run stays untouched |
| `trial.js` | Chapter 2, rounds 10 to 12, and both verdicts |
| `wild.js` | Chapter 3, rounds 1 to 8, played and ignored |

Every test also fails on page errors and missing files. Screenshots land in `tests/out/`. The bots cannot die, so nothing here says whether the game is too hard or too easy.
