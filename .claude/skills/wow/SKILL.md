---
name: wow
description: How to make Lightreapers a game people stop and stare at and want to keep playing. Covers the look, the light, the story, the feeling and the pull of one more round. Use this for ANY work that changes how the game looks, sounds, reads or feels (graphics, effects, skies, planets, expedition maps, title screen, menus, HUD, camera, music, dialogue, story scenes, round design, rewards), and whenever the owner says something looks flat, feels boring or is not wow yet, even when the request is only one small visual change.
---

# Making Lightreapers a wow game

The owner's goal, in their words: "make the game a wow game, fun, beautiful, intriguing, want to play more feeling".

Turn each word into a test you can actually fail:

| Word | The test |
|---|---|
| Wow | Somebody sees ten seconds over a shoulder and asks what game it is |
| Beautiful | Any paused frame could hang next to the intro paintings |
| Fun | Every kill feels good, and there is always something worth flying towards |
| Intriguing | The player can always name one question they want answered |
| Play more | When a run ends, the next thing was just out of reach |

If a change does not move one of these, it is polish for its own sake. Pick something else.

## One idea carries everything: light

The Harvesters come for light. The hero flies a ship with a sun in it. The squad has one lamp in the dark. So light is never decoration here, it is the subject:

- **The scene is dark, and brightness is spent.** Give it to the hero's fire, the gate, the Sun, danger and rewards. When everything glows, nothing does, and the hero turns into a white blob.
- **Colour says who.** Amber and white are human. Magenta and violet are Harvesters. Ice blue with old gold is the Court. Pale bone gold is the Sowers. Deep teal is the dark itself, and Martian signs glow in a lighter teal.
- **Things are lit from where the light is.** Ships from the Sun, floors from the lamp, walls from a muzzle flash. A thing lit from nowhere looks pasted on.
- **Dark means "you don't know yet".** Hide things in it on purpose.

## The target already exists

The owner's intro paintings, `concept/intro/1.webp` to `8.webp`, are the look of the whole game: teal black space with rust dust, amber light, a magenta gate. Open 1, 5 and 8 before you touch a sky, a planet or an effect. Open 3 and 4 before you touch an expedition. Then ask whether your picture could sit between them.

## How to work

1. **Look first.** `DIR=before node tests/tour.js <stops>` saves pictures to `tests/out/before`. Open them and write down the three weakest things in each.
2. **Fix the weakest thing**, not the one that is most fun to code.
3. **Look again** at the same stops, and at `SIZE=844x390` for phones. Put before and after side by side. Better, or only different? Can you still find the hero, the shots and the threats at a glance?
4. **Play it in motion.** A still hides jitter, flicker and slow effects. Save a few frames in a row, or a short video, for anything that moves.
5. **Measure.** See the speed rules below.
6. **Test, commit, publish in slices** the owner can judge in a minute, then say in two sentences where to look.

Be hard on your own pictures. The first version of an effect is nearly always too bright, too big and too fast.

## How graphics are made here

**Paint offline, draw simply.** Python scripts in `tools/` (numpy, scipy, OpenCV) paint skies, planets, the Sun, fire and ground into WebP files. The game only draws images with Canvas 2D. It looks the same on every phone and PC, needs no shader fallback, and the tests see exactly what players see. Real-time shaders were considered and dropped for those reasons.

- Keep the script next to its result, so a picture can be made again with one number changed.
- The owner paints ships, people, props and story pictures. Scripts paint what a painter can't: loops, tiles, skies, simulations.
- Dark gradients show bands. Add fine grain in the picture, and draw the shared grain tile over the sky.

`references/look.md` has the art direction for each chapter and the drawing recipes. Read it before any graphics work.

## Rules that keep it good

- **Readable beats beautiful.** Hero, enemy shots, objectives. If a pretty thing hides one of those, the pretty thing loses.
- **One big thing at a time.** One banner, one voice, one shake. Queue the rest.
- **Quiet makes loud.** Before a big moment, take things away: music, HUD, light. Then hit.
- **Every reward has a sound, a light and a number that moves.**
- **Never take control away for more than about four seconds in a fight**, and always let a click skip a scene.
- **No new system without removing noise somewhere else.** The screen is already busy.
- **Reduced motion**: respect `REDUCED` for shake, flashes and slow zooms.

`references/feel.md` has the moments, camera, sound and "one more round" recipes.

## Story

The story is good. What it needs is to be seen and to keep a question open. The thread that ties everything together is the **Ring of Twelve**. Read `references/story.md` before you write a line, a scene or a round name.

## Speed rules

- Target 60 frames per second on an ordinary laptop and a mid-range phone. Automatic quality steps already exist (`RES`, `BLOOM.on`); new heavy effects must hook into them.
- Anything that needs noise, blur or per-pixel work is made offline, or once at load, never per frame.
- Images are free compared with paths and gradients. A cached sprite beats `createRadialGradient` in a loop.
- New images should add no more than about 3 MB to the first load. Load chapter pictures when the chapter starts.
- The headless browser here has no graphics card, so its frame time is a worst case. Compare before and after, not against 16 ms.

## Where it stands

Keep this list honest. Update it in the same commit as the work.

| Part | Status |
|---|---|
| Space: skies, Sun, planets, crisp ships, light on ships | done, first version |
| Space: shots, explosions, hero, labels, glass panels, round dial | done, first version |
| Title screen: dawn over Europe, the blackout wave, the ring of lamps | done, first version |
| Expeditions: lamp shadows, wall height, landing sites, mist, the Ring of Twelve in the floor | done, first version |
| Moments: round cards, chain of light, comet, last kill, camera, music filter, radio, film ending | done, first version |
| Round names, teasers, Earth's lamps, the twelve stars, the lamp in Lagos | done, first version |
| Films for chapters 2 and 3, paintings behind the big scenes, the bench at the hearing | done, first version |
| A saved run for every chapter, the memorial wall for both crews | done |
| Expedition 5 and "The Appeals" | wait until the owner says go |
