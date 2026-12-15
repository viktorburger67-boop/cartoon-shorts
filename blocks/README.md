# blocks - 3D block-avatar Shorts (the look the user approved on 2026-12-15)

Three.js scenes drawn frame by frame on the CPU: suburban street, block avatars with small round heads, strand hair, textured clothes,
soft sunlight, one small lowercase caption word at a time, a cut about every 2 seconds. Everything is original: never copy a real
game's characters, logos or another creator's story.

## Make a video
1. `cd blocks && npm install` (once per session) and `pip install --break-system-packages pocketsphinx numpy scipy`.
2. Workdir `/tmp/<slug>` with `voice.mp3` (ElevenLabs), `narration.txt` (the exact spoken text) and, for names the dictionary
   does not know, `say.json` (`{"boing":"B OY NG"}`, ARPAbet). Run `python3 voice.py /tmp/<slug>`: prints every word with its NUMBER and time.
3. Write `stories/<slug>.js` (shots timed with those word numbers) and `stories/<slug>.audio.json` (music + effects).
   Read `stories/gravity-turns-off.js` first: it is the best example. `every-lie-makes-you-shorter.js` shows the bank vault, bedroom, coins, confetti.
4. Test: `node render.mjs <slug> /tmp/<slug> still mid .6` draws one frame per shot into `/tmp/<slug>/st` (about 1 s each);
   `still 0,40,300` draws chosen frames. Make a contact sheet with `montage`, LOOK at it, fix, repeat. 2-3 rounds is normal.
5. Build: `nohup bash build.sh <slug> /tmp/<slug> /tmp/<slug>/out.mp4 > /tmp/<slug>/build.log 2>&1 &` (12-16 min). Wait for BUILD DONE, then look at `/tmp/<slug>/qa.jpg`.
   After changing one shot, delete only the affected `seg_*.mp4` and build again.

## Thumbnail (every video)
Add `thumb:{at:<seconds of the strongest frame>, lines:[['GRAVITY','#fff'],['OFF!','#ff4a45']]}` to the story's export: 2 short lines, 4 words at most, a shocked face
in the upper half, nothing that spoils the twist. `node render.mjs <slug> /tmp/<slug> thumb` writes `/tmp/<slug>/thumb.jpg` (1080x1920, under 2 MB, without captions). LOOK at it.
After the build run `bash cover.sh /tmp/<slug> /tmp/<slug>/out.mp4` ONCE: it adds the thumbnail as the last 0.1 s and prints COVER_MS for TikTok.

## Story file
    import * as E from '../engine.js'; import {quick} from '../avatars.js';
    quick('ada', {...}); const shots=[[startTime,(d,u)=>{...}], ...]; export default {shots, hold:1.5, endText:'short question?'};
A shot = `[start, fn]`; start is `0` or `w(12)-.1` (word number 12). `d` = seconds since the cut, `u` = 0..1 through the shot, `E.T` = video time.
Every frame starts empty: each shot must set its background, light, people and camera again.

- `bg('B'|'L'|'R')`: street facing the bank / the pink houses / the blue houses. Change it between neighbouring shots.
- `light('day'|'drama'|'night'|'vault'|'room'|'void')`: drama = low orange sun; vault and room are indoor sets (add `V` or `B` to every x); void = black space with stars of your own.
- `P('name',{x,y,z,ry,n,up,gap,walk,lean,gz,gx,hx,hy,hz,f,L,R})`: draw a person. +z is toward the camera, ry turns (0 = facing camera, PI = back).
  `n` leg blocks (height), `up` jump, `walk: d*9`, `lean` forward, `gz` roll the whole body, `hx/hy/hz` head down/turn/tilt, `nob:1` no blinking.
  `L`/`R` arms `[forward, outward]` in radians: `[0,.1]` down, `[1.5,0]` pointing ahead, `[2.8,.2]` up, `[.3,1.5]` spread.
  `f:{eye:'open|wide|half|happy|closed', mouth:'smile|grin|open|shout|o|sad|smirk|wobble|flat', brow:'flat|angry|sad|up|smug', lx,ly:-1..1, blush:1, x:'tear sweat'}`;
  speaking: `mouth: talk('open','flat')`.
- `crowd([['name',x,z,ry],...], i=>({...}))`, `C(camX,camY,camZ, lookX,lookY,lookZ, fov, roll)`: ALWAYS move the camera a little with `mix(a,b,S(u))`.
- Text: `hud('14 m', y, colour, size, pop(E.T,w(88),.2))` (keep y 170-300, above heads), `bubble('nice hat!',x,y,74,k)`, `txt(...)`, `E.overlay(g=>canvas drawing)`.
- Effects: `poof(t0,x,y,z,size)`, `conf(d,0,-1)`, `setShake(.1)`, coins.
- Own props: `const p=prop(grp(scene)); box(p,w,h,d,colour|material,x,y,z,round); cyl(...); plane(p,w,h,tex(...),x,y,z)`; in a shot set `p.visible=true; p.position.set(...)`.
  New places (school, beach, castle, ship, lab...): build a `grp` far away (x = 300), hide it with `prop`, and use `light('void')` + `E.setFog(colour,30,120)`, or cover the street with big props.
- Framing: the picture is narrow. Half width = distance x 0.21 at fov 42. One person: distance 5-7; close-up 3.3-4.5 (aim at head height = n*.5+1.5); three people: 8-9.
  Captions sit at 69 % of the height: keep faces above them. Put people at different z. Nothing important under x = +-1.9 at distance 8.

`quick(name, {n:1-5, s:size, skin, hair:'short|side|buzz|spiky|curly|wild|long|bob|bun|pigtails|back|bald', hairColor, shirt, accent,
 style:'plain|stripe|plaid|overalls|hoodie|jacket|suit|labcoat|dress|tunic|armor', pants, shoe, hat:'cap|beanie|chef|cop|tophat|crown|straw|helmet|turban|wizard', hatColor,
 glasses, lashes, freckles, mustache, beard, cape:colour})`

## Sound file
`{"music":{"kit","bpm","key","seed","level":-13,"sections":[[wordNumber,mood],...]},"sfx":[[name,wordNumber,offsetSeconds,gain 0.1-1],...]}`
- kits: toybox, island, arcade, lofi, funk, circus, spy, orchestra, space, western. bpm 84-140, key 55-67. moods: happy, proud, wonder, calm, sad, sneak, tense, silence (use silence right before a reveal).
- sfx: whoosh, whoosh_big, pop, boing, boing_up, thud, ding, ding_low, bell, tick, creak, gasp, crowd_angry, cheer, claps, coins, twinkle, fall, rise, wind, sting, buzz, splash.
- EVERY video gets its own kit + bpm + key + seed. Check USED.md and add a line.
