# Voices

Every line in talks, on the radio, in the expeditions and in the opening films is spoken. The voices are made with [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0, free to sell), on an ordinary processor. Nothing here is published with the game.

## How the game finds a voice

- `concept/vo/<hash>.mp3`, where the hash is made from `en|<speaker>|<line>` (`LrVo.key` in `vo/player.js`). `vo/keys.js` lists the recordings and how long they are.
- **A line that changes loses its voice** and is only shown as text, until it is recorded again. The same goes for a new line.
- The films use `en|<line>` without a speaker, `VO_KEYS` in the game, and `cues` for when each sentence starts.
- A speaker can hand a line to someone else (Rask to Juno, MIMER to Okoro, the squad to its great-grandchildren), so many lines are recorded by several people. `jobs.js` decides who.

## Recording new lines

In an empty folder outside the repo, with `npm i kokoro-js acorn acorn-walk` and `pip install --target pylib lameenc`, and these scripts copied into it:

```
node extract.js <repo>                          finds every line: lines.json and dyn.json
node jobs.js <repo>                             who says what: jobs.json
node films.js <repo>                            the narrator: films.json
VO=<repo>/concept/vo node voices.mjs jobs.json wav <cache>      records what is missing
node asr.mjs jobs.json wav <cache>              reads the recordings back and prints the odd ones
python pack.py pylib wav <repo>/concept/vo films.json jobs.json extra.json      mp3 files and keys.js
```

- `extra.js` holds lines that are put together while playing (directions, ship names) and is run after `jobs.js`: `node extra.js "rask|A line."`.
- Use a short path for the cache, or the model fails to load on Windows.
- `tests/lines.js` and `tests/bot.js` print the lines that came up without a voice.

## The cast

Voice, pace, pauses, accent and effect for each speaker are in `CAST` in `voices.mjs`, and how names are pronounced in `SAY`. The owner chose Lind (`am_onyx`, slight Nordic accent, calm) and Saarinen (`bf_emma`, light Finnish accent, tired). The others are suggestions.
