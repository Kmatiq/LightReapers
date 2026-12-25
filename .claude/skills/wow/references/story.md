# The story

Canon is in `concept/storyn.md` and `concept/chapter3-story.md`. All spoken lines are in `concept/dialogue-full-game.md`. This file is about how to make people care and keep wondering.

## The Ring of Twelve

One picture runs through the whole game: a ring of twelve lights where the seventh burns gold.

It is the docket: the twelve sowings the Compact planted. We are number seven. The player sees the ring for hours before anybody explains it.

| No. | Docket says | How its light looks |
|---|---|---|
| 1 | Harvested, collector unknown | dark |
| 2 | Growing | steady |
| 3 | Growing | steady |
| 4 | Harvested, filed, stored | dark, with a faint gold edge |
| 5 | Growing | steady |
| 6 | In harvest, overdue | flickering |
| 7 | Us | gold, the brightest at first |
| 8 | Planted | faint and small |
| 9 | Harvested, collector unknown | dark |
| 10 | In service | dim, cold blue |
| 11 | No answer | too bright, and brighter every chapter |
| 12 | Harvested, collector unknown | dark |

Where it shows:

- **The round counter.** Twelve rounds, twelve lights. Survive one and it lights up. Nobody comments on it.
- **The rim of the gate**, from round 1, with the lamps as in the table.
- **The vault floor (expeditions 2 and 4) and the archive on Triton.** The ring is cut into the floor. When the squad walks in, the lamps wake one by one, clockwise, each with its own note. The dead ones only click. Number eleven is brighter in every later expedition.
- **The Granary.** The biggest one, still to be built.
- **The title screen**, where the player relights it by playing.
- **The sky.** Twelve real stars up to the left, in the same order (`drawTwelve`). Star twelve goes out in chapter 1, round 7, while the player is watching. MIMER notices. In chapter 2, round 7, MIMER has found four gaps that "sit on a clock".

Each step answers one question and opens a larger one:

1. What do they want? Light.
2. Why from us? We were planted.
3. Who else was planted? Eleven others. Look at the ring.
4. What happened to them? Read the docket. Four are dark, and three of those have no name on the receipt.
5. Who took them? The one that never answers.
6. What does Eleven want? (The Appeals. Not built. Never answer this early.)

Never explain the ring before chapter 2, round 6. Characters may notice it, argue about it, and be wrong.

## Earth's lamps

The second thread, and the warm one. In chapter 1 people turn their lamps off because they think it helps. The night side gets darker every round, and the line on each round card follows it. In round 12 every lamp is off except one, in Lagos. After the last fight the rest come back on, and that is the last picture of the chapter. If Earth falls, they go out for good.

Lagos is not explained. It may come back (a law student there writes to the Court in chapter 2, round 10), but never as a joke.

## How a beat is told

Use the strongest form the moment can carry:

1. **The player sees it happen** in the game: a star goes out, city lights die one by one, the gate stops pulsing.
2. **A scene**: one painting, slow camera, two to four lines, a sound. For turning points only, about six per chapter.
3. **Radio** during play: one or two lines. Never more than three people in a row.
4. **A find**: a note or a mural that rewards looking.

If a line describes what the player just saw, cut the line.

### Paintings behind the talk

A line can carry a picture. While the lines share one, it fills the screen behind the dialogue box and moves slowly; when a line has none, the game is back.

- **At the start of a round:** add a row to `SCENES`: `[picture, first line, last line]`. Start it on the line that first mentions the thing, not before.
- **Anywhere else:** `say('lind', 'text', { pic:'intro/7' })`. Pictures are named from `concept/`, without `.webp`.
- At most one painting per round, and only for something the player can't see from the ship: a room, a face, a wall, a place far away. A battle is never covered.
- Check what the player has found so far. "The sowing" hangs in expedition 2, so it can't be shown before round 8.

### The opening film of a chapter

`FILMS[chapter]` lists the shots: picture, camera move, mood of the music, one line. It plays the first time the chapter is started on a device and can be seen again from "Choose a mission". Four to six shots, one thought in each, and the last line makes you want to press start. The best cut is a pair: "We expected an army." / "They brought a courtroom."

An upright phone shows only a third of a wide picture, so there the camera slides across it. Add every new picture to `FOCUS`: where the slide starts and where it ends, in percent from the left. End on what the shot is about.

The pictures `c1_9` to `c3_4` in `concept/intro` come from `tools/film.py`. The owner may replace any of them with a painting under the same name.

## Round names and teasers

Every round has a name, shown like a chapter title. Short, concrete, a little ominous: "First Light", "The Quiet", "Deleted Files".

After each round, the build screen shows one line about what comes next. It should raise a question, not give orders. Good: "The gate has stopped pulsing. It has never done that." Bad: "Prepare for the boss."

## Voices

Read nearby lines first. Then check:

- Would a tired person say this out loud on a radio?
- Is there a concrete thing in it: a coffee machine, a coat, a number?
- Can it lose three words?
- Is it funny because of who says it, not because it is a joke?

| Who | Sounds like |
|---|---|
| Lind | Weary, blunt. Says the kind thing last and quickly |
| Rask (Vega) | Sarcastic, and counting heads all the time |
| Saarinen | Precise. Guilt behind every sentence |
| Sato | Technical, cheeky, distracted by the interesting part |
| Osei | Calm. Jokes to steady others |
| Hale | Practical. Beds, blood, time |
| Volkova | Two words |
| Berg | Nervous, says too much, notices the thing that matters |
| MIMER | Dry. Fond of the pilot, would never say so |
| Okoro | Grave, exact, now and then very dry |
| Juno | Flippant, until it counts. Calls Vael "the Judge" |
| Clerk, Vael | «ALL CAPS». The law, without anger |
| Signal | ▚ broken caps ▞. Never threatens. States facts, like a farmer |

Things that make a line feel machine-written, all of which the owner has sent back: neat threes, "not X but Y", speeches about hope, characters explaining the theme, everybody being witty in the same way, and naming the feeling instead of showing it.

## Threads that may be used

- The painter left one ship on the ground in the mural "The flight", dark, with its door open.
- The cell on Triton: "We were Sowing Four. Ask them where we are now."
- Maria and Ares-2: Lind's loss, Saarinen's guilt.
- Three in, three out. Vega counts. When the count is wrong, it hurts.
- The last lines of the whole game: "The queue's empty. What do we do now?" / "Leave a light on."
