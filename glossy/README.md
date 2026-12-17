# glossy - the user-approved look (Dec 15, 2026)
Round WHITE faces with thin features, thick black outlines, slim bodies in layered clothes, inside a bright 3D world with a shiny, reflective floor.
Reference episode: `episodes/pirate` ("This Pirate Never Spilled A Drop", 47 s). Everything is drawn in code: no ElevenLabs pictures, video, music or effects.

## Files in a work folder (made by `bash new.sh /tmp/<slug>`)
| File | What it is | For a new episode |
|---|---|---|
| lines.txt | narration, one spoken phrase per line | rewrite |
| voice.mp3 | the ElevenLabs narration | `python3 seg2.py voice.mp3 lines.txt` (best, needs pocketsphinx) or `python3 seg.py voice.mp3 lines.txt` -> vo_t.wav, tl.json (fits itself; if it reports MISMATCH, split or join lines where the pauses are) |
| world.js | the 3D place (three.js): textures, sky, floor, buildings, props, lights, post | REBUILD the place. Keep the renderer, helpers (tex, planks, mat, box, cyl, add), clouds, floor shader with `refl`, lights, AO/post and `renderWorld` |
| rig.js | 2D characters and props | keep `person`, limbs, `face`, eyes, mouths, `drop`, `splash`, `arrow`, `cloudT`; make NEW costumes: an entry in `C`, a branch in `head`, clothes in `person` |
| main.js | shots, camera, effects, captions, `thumb` | rewrite the `shotAt(...)` list; keep the frame function, `P`, `walk`, `sc`, shadows, reflections, `sil`, `caption` |
| snd.py | music and effects -> mix.wav | new kit, key, tempo, melody, stops and cue list |

## Steps
1. `bash new.sh /tmp/<slug>`; write lines.txt, get voice.mp3, run seg.py. `S(n)` / `En(n)` in main.js are the start / end of line n (from 1).
2. Build the world; test: `node render.mjs s 0.0,5.0 st` (seconds, output folder; about 1.5 s a frame).
3. Make the cast; draw a test sheet of everybody standing, pointing, shocked, laughing.
4. Write the shots, then draw one still per shot plus the action moments, montage them and LOOK.
5. `nohup bash build.sh /tmp/<slug> /tmp/<slug>/<slug>.mp4 > build.log 2>&1 &` (15-25 min, wait for BUILD DONE; run again to resume). Look at qa.jpg.
6. `node render.mjs thumb thumb.jpg`, then `bash cover.sh /tmp/<slug> <video>` once (prints COVER_MS and brings the file under 45 MB).

## Shot format
`shotAt(start, end, t => ({cam:[x,y,z, lookX,lookY,lookZ], roll, camroll, shake, blur, w:{...world state}, E:[characters], fx(){ overlays }}))`
- `P(kind, x, z, state, extra)`: deck position x (-2.5..2.5), z (bigger = nearer). State: eyes (shock big calm half squint angry happy sly), mouth (flat smile frown smirk o O grit laugh wob), hl/hr = hand targets from the hip (y negative = up), gl/gr grip, lean, rot, drop, sweat, dir -1 = mirrored, fl/fr feet, `...walk(phase, stride, lift)`.
- Wide: camera z 8-9.6. Medium: 6-7.5. Close-up: 3.6-5. For 3 people side by side keep x within +-0.9 and camera z above 6.8, otherwise they are cut off.
- `blur:1` with a big cut-away drawing in `fx` is the "how it works" scene.

## Keep / change (user, Dec 15)
KEEP: the look, the narrator and his speed, the sound-effect functions and mix levels, the visual effects. CHANGE every time: idea, story shape, place, cast, props, gags, melody. No pirates, ships or soup again.

## What works (from a 3.5M-view reference; never copy its characters, scenes or words)
- Action inside the first half second; a question the viewer needs answered; every attempt bigger and dumber; physical gags that work without sound.
- If there is a true reason to explain, show it in a close-up cut-away in the last third.
- The end flows back into the start. The pirate plot itself is only one of many possible shapes, at most once a week.

## Traps already solved
- Set G.globalAlpha only between G.save/G.restore in character extras; `sil` restores it for the shadow and reflection passes.
- Raised arms: leave `el`/`er` out, the elbow picks the outward side.
- Captions sit at y 1492; keep the key prop above y 1400. Big props in front of a face: lower the hand target or move the camera look point down.
- Check that forces, spills and arrows point the physically right way.
- Characters high in the air under a tilted camera: give the entity `wy:<height in m>` instead of `y`, then its position and size follow the 3D camera (main.js of the 2026-12-16 episodes). `y` is only right for small hops.
- Text on a world.js texture is drawn before main.js loads the font: put `await document.fonts.load('900 60px MB')` before the first sign.
- A carpet or road on the floor must be painted INTO deckT; a separate plane blocks the reflection pass.
- Person with a beard: set `my:200` in the wardrobe so `face` draws no second mouth.
- `alpha(1-u)` on outlined puffs shows ugly rings; use min(1,(1-u)*3) so they only fade at the end.
- Hook and reading props: lolly, spoon, mug next to the cheek, not in front of the eyes; a load carried overhead sits on the hat (`h.hd`), not in the hands, or it hides the face.

- Camera that travels deep into the scene (cam z below 0): the roll for the 2D people is now measured at the look point, not at the origin, which was behind the camera and turned people upside down or out of the picture (main.js of the 2026-12-17 episodes).
- The narration comes out 25 % longer some days: use `seg2.py` (forced alignment with pocketsphinx; a line starting with # is cut from the voice) instead of seg.py, then no line break needs a pause and whole sentences can be dropped to reach 54 s.
- Big pop-up words (MOO, BURP) near an edge: clamp x to 250-830, otherwise they are cut off; check a still at the moment the word is fully open.
- Fixing one shot after the build: `node render.mjs v <from> <to> p1.mp4` for those frames and overlay them, no full rebuild needed.
- Smoke and dust: shrink the puffs at the end instead of fading them.
- A second place in one video: put both sets in groups in world.js and switch with `w.town` / `w.lab` (also swaps the floor map).
- 3D audience: drawn fans on planes in world.js, `w.mood` n/c/s and `w.cheer`.

## Wardrobe (since 2026-12-16)
`episodes/knight-guards-empty-chest/rig.js` is the better starting rig: costumes are one line of options in `C` (coat, cape, skirt, fur, vest, buttons, satchel, scarf, mask, lashes ...) plus one entry in `H` for the hat, hair and beard. It already has 19 people from two casts. Make NEW people for every episode; do not reuse these as a main character.

