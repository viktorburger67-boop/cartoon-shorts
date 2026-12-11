# Retention playbook (read before writing EVERY story)

The problem: ~60% of viewers leave in the first 5 seconds. Every video must be built to stop the scroll
in 1-2 s and to keep people to the very last word.

## What the "In this town" wave does (notes, Dec 2026 - never copy)
- Huge, saturated trend: ~1,750 videos / 475M views on the TikTok sound alone; thousands of channels.
  Momentum is fading (creators per week down ~70% from the peak), so the plain "everybody X, except me" line
  is no longer enough on its own. Most copies use blocky game-style 3D kids and the same "huss" chant.
- The winners pack rule + exception + stakes into ONE line, show the cost of being different, give the odd
  habit a PUBLIC win in front of a crowd, and end with a callback where the town copies the hero.
- Our edge: clean 2D flat cartoon (not game-style 3D), a real lesson or true fact, and a twist the viewer
  doesn't see coming. That is what makes ours different in a feed full of copies.

## Rules for every video
1. FRAME 0 IS THE HOOK. No title card, no intro, no slow establishing shot. The first frame shows a face with
   a strong emotion or a conflict, and the first word is spoken at 0.0 s.
2. MUTE-PROOF HOOK. ~2/3 of TikTok views start muted. Shot 1 (and usually 2) gets a top "label" that states
   the stakes / open loop in 2-6 words (e.g. "DAD BET $10 I'D QUIT", "HE CHOSE THE PENNY").
3. OPEN A LOOP IN THE FIRST 5 SECONDS. Line 1 = rule ("In this town, ..."), line 2 = the exception plus a
   stake, bet, mystery or flash-forward that is only resolved at the very end.
4. A NEW PICTURE EVERY 2-3 SECONDS. 16-18 shots, 1-2 short sentences each. Never 3 shots in a row with the
   same framing. Use "zoom": "punch" on hooks, surprises and the lesson line.
5. RE-HOOK IN THE MIDDLE. Around 40-50 % of the video put a line like "But here's what nobody tells you..."
   or a reversal, plus a punch zoom. Use "label" counters (DAY 1 / DAY 7 / DAY 200, $5.12 -> $5,368,709)
   so viewers want to see the next number.
6. A JOKE EVERY ~8 SECONDS. Bubbles say something EXTRA and funny, never repeat the narration.
7. ESCALATE, THEN PAY OFF IN PUBLIC. Doubters (friend, parent, teacher, boss) -> the hero looks wrong ->
   the twist proves the lesson in front of everyone -> the doubter switches sides.
8. END ON THE LESSON, LOOPABLE. Last line is short and quotable and talks to the viewer ("...Like today."),
   ideally echoing line 1 so the replay feels seamless. No outro, no "follow for more" card.
9. ONE TRUE FACT, made visual (label), and only if it is certainly correct.
10. LENGTH 45-60 s (175-200 words). Every line must earn its place; cut anything that doesn't move the story.
11. CLEAN AND ORIGINAL. No game/show names or looks, no brands, no real people, no copying other creators.
12. POST COPY: the YouTube title and the TikTok caption tease the open loop ("Would you take the penny?") and
    invite a comment; never give away the twist.

## Camera (user request, Dec 11)
The camera must MOVE even though the cartoon is 2D: flat.py draws a big stage (1.5x the frame) and a virtual
camera travels inside it every shot - tilt down/up, pans, crane, push to the face, pull out to a wider view,
fast whips with motion blur, punch-ins, plus a slight handheld drift. It always keeps every character and
bubble in frame and above the caption band. Pick a move per shot with "cam" (tilt_down, tilt_up, pan_left,
pan_right, push, push_face, pull, crane, whip_left, whip_right, punch, drift) or leave it out and flat.py picks
a varied one automatically. Use whips on surprises, tilt_down on new locations, push_face on emotional lines.

## Living world (user's reference video, Dec 11 - copy the techniques, never the story)
Notes from the reference (a ~60 s stick-figure story Short with a moving camera):
- A new picture about every 1.5-2.5 s, often several shots inside one sentence; quick cross-dissolves when the
  place changes (flat.py does that automatically when "bg" changes).
- The camera never stops: crane up from a group to a wide view, track people walking ("cam": "follow"),
  tilt down onto an object, push in on the speaker, whip to a reaction.
- The world is busy: several characters per scene doing DIFFERENT things - marching, running, one falls over,
  one sleeps ("Zzz"), one dances, one crawls - plus background extras ("crowd") at different depths.
- Random animals wander through (pig, chicken, dog, cat, crow, duck, cow, sheep); flat.py adds one at random in
  many outdoor/home shots, or set "animals" yourself and make them part of the joke.
- Story props on screen: signs with short text ("FREE POTATOES | BY ORDER OF THE KING"), fences, sacks,
  crates, market tables, bushes, a cake, a trophy. Signs are great mute-friendly jokes.
- Wide "establishing" shots of the place (even with tiny or no characters) between dialogue shots.
- Narration speed: about 3.4-3.7 words per second with almost no pauses. Our 1.05x + 0.12 s pauses gives
  ~3.45 words/s, which matches - keep it.

Sources: virlo.ai trend tracker ("In This Town Everybody Goes Out Partying... Except", Dec 2026),
clippie.ai format guide, dev.to "Hook Engineering: the first 3 seconds" (2026).
