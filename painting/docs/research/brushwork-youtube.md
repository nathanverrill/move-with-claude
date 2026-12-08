# Brushwork: what painting teachers say on YouTube

Research notes for a skill that tells a robot arm (one brush, upright easel) how to make each kind of stroke. Gathered December 2026 from the transcripts of 20 YouTube lessons (oil, acrylic, watercolour, Chinese brush), fetched with `youtube-transcript-api` 1.2.2 in a throwaway Docker container. The raw transcripts are not kept in the project (copyright). Everything below is paraphrased; a few short phrases are quoted, at most one per video.

**How to read it.** Each stroke type lists the fields the robot needs: brush, load, handle angle to the canvas, lean relative to travel, pressure, start, move, stop, mark. A field is left out when no teacher said anything about it. Sources are given as `[code m:ss]`; the codes are in the video list at the end. Timestamps are the start of the 30-second transcript chunk where the point is made, so they are accurate to about ±30 s. Several auto-captions (marked "fragmentary" in the list) are missing words, so those points are less certain.

**Angle convention.** "90°" means the handle is perpendicular to the canvas and only the bristle tips touch. "On its side" means the handle is nearly parallel to the canvas and the flank of the bristles touches. Teachers almost never say which way the handle leans relative to travel. Where they do, it is noted. Otherwise it can be inferred from the physics of each stroke: a pulled (trailing) brush gives a clean mark, and a pushed (leading) brush splays and spikes.

---

## Things common to every stroke

- **Brushwork begins on the palette.** How much paint is loaded, where it sits (tip or deep in the belly), and how the bristles are shaped decide what mark is possible [FF-PN 0:31, 1:02]. To refine the load you can drag the brush across a clean part of the palette to remove the excess, shape it into a chisel edge, or rotate it so the paint sits where you want [FF-PN 1:33]. A test drag on the palette previews the stroke [FF-PN 11:44].
- **Work the brush into the pile.** If you dip into a smeared-out pile, the colour changes within about 3 strokes. Instead, work the brush into a substantial pile, wipe it on a towel, and pick up fresh paint [DMP-L 3:10–3:40].
- **How much paint.** Load just enough for full coverage, and no more [DMP-L 8:17–8:48]. Thick ridges of paint at the edge of a stroke catch the light (horizontal ridges under top light especially), so level them [DMP-L 4:10–5:43]. Ian Roberts sees the same glare from horizontal strokes and switches to vertical strokes [IR 2:55].
- **Reload often. Teachers give numbers.** Farges: no more than 3 strokes, then back to the palette [FF-PN 12:46] and [FF-B 6:15]. In another video he says 3 to 5 strokes [FF-E 3:42]. Sargent is cited as spending most of his time loading his brush on the palette [DMP-L 0:36]. Ian Roberts: keep refilling or the colours go muddy [IR 5:13].
- **Positive and negative strokes** [FF-PN 4:06–10:12]. A positive stroke leaves more paint on the area than before. A negative stroke leaves less: it lifts, spreads or thins. Every stroke runs down from positive toward negative as the brush empties. Beginners make negative strokes without meaning to (scrubbing, spreading too little paint), and that gives dull, muddy, overworked paint. This is a useful state variable for a planner: track paint left in the brush.
- **Grip and distance.**
  - Hold the brush at the end of a long handle, about one brush length from hand to canvas. Use an overhand grip "like bowing a violin", not a pencil grip [CL 5:36, 8:08].
  - Farges's "variables" are: joint (fingers, wrist, elbow, shoulder), grip point (ferrule, middle, end of handle), angle (acute, 90°, obtuse), pressure, and speed. Beginners hold near the ferrule at about 90° and press hard [FF-H 0:32, 2:10–4:35]. Loose work means holding at the end and moving from the arm; tight finishing means holding near the ferrule and moving the fingers [FF-H 9:29–10:07].
  - Watercolour teachers say the same thing: hold toward the end of the shaft for momentum [IX 1:02], and near the tip only for figures and precision [CW 11:34].
  - For dead-straight lines, move the arm rather than the wrist [EmJ 11:20]. In Chinese brush, a long line comes from the arm with the wrist relaxed and the handle held high [YTA1 8:30].
  - Bob Ross instructor: hold mid-handle, neither choked up nor at the end [BR 1:04].
- **Easel.** Chelsea Lang keeps the panel perfectly vertical and stands square to it. She paints at about her eye-to-chest height and steps in only for detail, using a mahl stick for fine work such as eye highlights [CL 4:06–7:08]. Will Kemp, toning a canvas, angles the brush down (handle low, not high) for a smoother finish [WK2 4:30].
- **Brush choice.**
  - Use the largest brush that can do the job [FF-H 11:14] [FF-E 13:01]. Paint Coach states this as a rule: always use a bigger brush than you think you need [PC 3:33].
  - Use the whole width of the brush, making shapes rather than thin lines [CL 11:40].
  - A flat's square edge pushes paint out to both sides, so it gives hard edges; a filbert's curved tip feathers [WK 2:11–2:43].
  - Soft brushes (long filberts, "combers") only work when well loaded [CL 2:04].
- **One stroke, then leave it.** "Paint it and leave it" [IR 0:33]. Lay down one shape in one motion. Don't use 13 marks [CL 13:17–13:47]. Helen Van Wyk calls painting "aggressive and positive" and says not to paint and smooth at the same time [HVW 20:54].

---

## 1. Flat stroke (laying in a shape)

- **Brush:** flat or filbert; long-handled hog or a soft long filbert [CL 1:33].
- **Load:** generous: enough for full coverage [DMP-L 8:48]. Sit the paint at the tip of the bristles, not buried in the belly [FF-PN 1:02].
- **Angle and orientation:** orient the brush so the mark is as wide as the brush, with the flat face moving broadside rather than edge-first [CL 11:40]. Lang uses two angles:
  - Perpendicular (90°): only the bristle ends touch. Good for block-in, and lets you stand back [CL 10:40, 17:24].
  - On its side: deposits more paint and builds texture [CL 10:40].
- **Pressure:** moderate. Pressing hard to make up for an underloaded brush kills the texture [CL 16:21].
- **Move:** one confident pass. To change width mid-shape, rotate the brush slightly about its handle axis rather than making extra strokes [CL 13:17]. Ian Roberts lays one stroke, then flips the brush over to get a second stroke from the other face before reloading [IR 5:13].
- **Mark:** an even band as wide as the brush, with some bristle texture.
- **Direction:** stroke direction should follow the form. Use vertical strokes for foreground grass and plants growing upward, and horizontal strokes for flat, distant planes [IR2 5:41, 9:00].

## 2. Chisel / edge line (cutting an edge)

- **Brush:** flat or bright on its thin edge. Helen Van Wyk calls the bright her "most reliable" brush [HVW 21:24]. Kevin Hill uses the chisel edge of a 3/4" flat [KH 9:21].
- **Load:** shape the bristles into a chisel on the palette [FF-PN 2:04]. Bob Ross loads the fan or flat by pulling both faces through the paint with a slight wiggle, which puts a fine edge on it. Then, for a crisp highlight, push the tips straight back into the paint so a small ridge of paint sits on the top edge [BR 5:11, 10:47].
- **Angle:** the thin edge leads, with the flat faces parallel to the direction of travel.
- **Pressure:** light, a slice or skim over the surface [KH 8:50].
- **Move:** cut the shape against the background: paint the object's edge by cutting the neighbouring colour into it [HVW 21:55]. Van Wyk works "from the top down" and corrects each shape with the next tone [HVW 22:32–24:26].
- **Mark:** a hard, crisp edge or a thin line. Kevin Hill uses it for rock highlights and mountain ridges, and pulls the shadows the opposite way to the highlight [KH 11:58].

## 3. Tapered round line (thick to thin, thin to thick)

- **Brush:** round (sable or synthetic with a good point), or a liner or rigger for grass.
- **Load:** watercolour: a wet brush and a "puddle" of paint, so the stroke lasts [EmJ 4:38–5:08]. Chinese brush: ink on the tip and a little in the middle, not the whole head [JB 1:35].
- **Angle:**
  - EmJ (watercolour) uses three holds: vertical (90°) for thin lines with light pressure; 45° for thick-to-thin lines with heavy pressure; and the brush on its side for blending [EmJ 10:49–15:24].
  - Chinese "centre tip" (zhongfeng) stroke: handle upright and perpendicular to the paper [YTA1 2:34] [JB 2:05].
- **Pressure:**
  - Varying pressure is what makes the taper.
  - EmJ: press down toward the heel (where the hairs meet the ferrule) but never onto the ferrule. A good brush springs back [EmJ 13:22–14:24].
  - Yang (Chinese brush) divides the hair length into thirds: pressing only the top third is "light", pressing the whole head is "heavy" [YTA2 1:34–2:36].
- **Start and stop:** taper the end by lifting. Start light and press, or press and lift [IX 3:07]. "Press, drag, pause, turn and lift", like calligraphy [CW 19:59]. A leaf or teardrop ends in a flick to a point [IX 7:44].
- **Speed:** a straight line must be fast; slow lines wobble [IX 3:07–3:39].
  - With a stiff bristle brush, use only about half pressure so the paint lasts the length of a long thin line [IX 15:22].
  - Kevin Hill's liner grass: think of the motion as a circle of which only part touches the canvas. Do light blades first, then darks. As the paint runs out the blades get thinner, so use that [KH 15:36–16:38].
- **Mark:** a line whose width follows the pressure. Light, top-third contact gives blurry edges; whole-head contact gives a darker, well-defined stroke [YTA2 2:04–2:36].

## 4. Dab / stipple / tap

- **Brush:**
  - Filbert, tapped [KH 5:07–6:13].
  - 1" flat tapped with the back of the brush, for soft background trees [KH 2:01].
  - A round dabbed with tip and belly [IX 16:58].
- **Angle:** roughly perpendicular for a tap.
- **Move:** tap or stab straight in and straight out, with no sliding in the canopy [KH 5:37–6:13]. Rotate the brush and vary direction between dabs, and alternate tip and belly so the marks don't repeat [IX 17:28].
- **Mark:** a cluster of small marks; Kevin Hill uses them for foliage.
- **Disagreements:**
  - Mark Carder warns that "pokey pokey" stippling used to blend gives the same lifeless result as smooth back-and-forth blending [DMP-B 1:32].
  - Café Watercolor says don't dab: make one confident stroke [CW 8:53].
  - Ina Xi accepts dabbing when each dab must stay visible (wave ridges) but warns against dabbing into one big repetitive shape [IX 16:24–16:58].

## 5. Scumble

- **Load:** a relatively dry, slightly underloaded brush [FF-PN 8:11].
- **Pressure:** very light.
- **Move:** drag lightly over a darker underlayer. The paint catches only the canvas grain and lets the lower layer show through. Farges places it between positive and negative strokes [FF-PN 8:11–8:41].
- **Mark:** a broken, semi-opaque veil.
- **Fallback, not from a transcript:** written guides add that scumbling uses more paint and less pressure than dry brush, goes over a dry underlayer, and that a wet brush smooths the texture away. The dedicated scumbling videos found (Waddell, Mary Garrish, Mark Liam Smith) had no transcript or could not be fetched.

## 6. Dry brush

- **Load:**
  - Watercolour: a brush with too little water, or one dipped once into dry paint, gives "dry brush action". Thin, broken coverage that is a technique when wanted [EmJ 2:05–2:35, 5:08].
  - Oil: knocking paint off a soft brush leaves an almost transparent mark [CL 15:51].
- **Angle:** on its side, pressed and dragged sideways. On rough paper this leaves broken, sparkling texture [CW 7:22].
  - Ina Xi holds the brush almost parallel to the paper and rotates it during the stroke, with only part of the hair touching. This gives random textured edges for foliage and clouds; it works with stiff bristle brushes too [IX 1:33–2:33].
  - Chinese "rub" stroke: dry brush angled to the paper, light pressure [YTA1 5:51–6:23].
- **Speed:** in Chinese brush, a dry brush moved fast gives "flying white", streaks of paper showing through [YTA1 3:40].
- **Mark:** broken colour over texture.

## 7. Glaze

- **Coverage is thin in the transcripts.** Farges's glazing videos and Will Kemp's glazing course could not be transcribed (blocked or paywalled).
- **Transcripts only touch it in passing:**
  - Café Watercolor ends a demo with a warm glaze over the sunlit grass and house to warm the light [CW 26:07].
  - Farges mentions glazes as a layer where repeated strokes are acceptable [FF-E 6:49].
- **No physical detail** (load, angle, pressure) was recorded; this gap needs a different source.

## 8. Impasto / loaded stroke

- **Load:** heavy: scoop "a gob" [HVW 22:32], or "a big whack of paint" [IR 3:28]. Soft long filberts need a lot of paint [CL 2:34].
- **Angle:** on its side, to build paint and texture [CL 10:40].
- **Pressure:**
  - Bob Ross bushes: push up so the loaded brush squashes paint off [BR 12:50].
  - Farges: firm pressure with a full brush is the "strongly positive" end of the range [FF-PN 10:12].
  - Lang: with enough paint, a very light touch makes the bristle texture show [CL 16:21].
- **Move:** deposit and leave; don't go back over it.
- **Mark:** thick, textured paint.
- **Caution:** Mark Carder advises the opposite for medium-rich paint. Level ridges, because thick paint wrinkles and makes glare spots. Van Gogh-style impasto needs stiff tube paint [DMP-L 5:43–7:15].
- **Fallback:** Malcolm Dewey's impasto video was blocked; its description only says impasto adds texture and that beginners fear it.

## 9. Blending / feathering

- **Two schools, and a real disagreement.**
  - *Clean dry brush:*
    - Bob Ross: soft blender or 2" brush in little circles, lifting off gently with "two hairs and some air". Over-blending makes the cloud disappear [BR 3:08–4:10].
    - Kevin Hill: blender brush, using just the top of the brush in circles [KH 3:35–4:06].
    - Will Kemp: a soft sable round feathers the edge without leaving a mark [WK 3:45]; a filbert's curved edge feathers, where a flat's square edge won't [WK 2:11].
    - EmJ (watercolour): clean, damp brush laid on its side at the edge so the colour bleeds out [EmJ 15:24–17:28].
  - *Loaded brush only (Farges, after Harold Speed):*
    - Never brush two tones together with an empty brush; that dulls the colour [FF-B 1:08–4:42].
    - Load a brush with the in-between tone and lay overlapping "scales" like fish scales, pressing lightly so the paint flows together [FF-B 7:15–9:24].
    - Same in the exercise video: blend black and white by laying grey, not by mixing them on the canvas [FF-E 5:46].
- **Pressure decides whether colours mix** (Farges's single-stroke exercise) [FF-E 1:00–2:35, 12:01]:
  - Light pressure keeps the bristles from compressing, so a fresh stroke sits on the wet layer without mixing.
  - Firm pressure compresses the bristles and blends.
  - Too light and the paint won't transfer. Too steep an angle and the bristles sink in and blend. Too slow and the paint sticks.
  - The stroke "has to go fast".
- **Lang's wet-into-wet rule** [CL 11:10]: load well, turn the brush on its side, and apply "ever so softly". The new paint then lies on the wet layer without turning to mud.
- **Helen Van Wyk:** place two colours side by side, then work along the join with half the brush on each and without lifting off. Then smooth [HVW 35:08–35:39].
- **Mark Carder** [DMP-B 1:01–2:33]:
  - Both regular left-right blending ("blendy blendy") and stippled blending are wrong.
  - Join two colours with irregular, abstract movement: poke, twist, roll and drag the brush.
  - Judge the texture from about 7 ft away.

## 10. Broken colour / single touch

- **The principle:** keep colours separate and fresh, laid side by side and not mixed on the canvas. Carder praises this in a student's work [DMP-S 5:03, 14:48].
- **Physical detail:** the only source is Farges's single stroke laid over wet paint without mixing: light pressure, loaded brush, fast [FF-E 0:00–1:31] (see 9).
- **Fallback:** the dedicated video (Dianne Mize, "Broken Strokes") was blocked. Its chapters show a demonstration of blended strokes, then broken strokes, then broad strokes.

## 11. Comma, S and twist strokes

- **Comma:**
  - Kevin Hill, detail round: set the brush down, flip it side to side, and move the hand round so each comma touches the next [KH 12:30–13:01].
  - "The slower you go the smaller they are" [KH 13:34].
  - For highlights, start outside the dark and work into it, so the edges don't go muddy [KH 13:34–14:04].
- **Rounded shape:**
  - Ina Xi: start at the middle and go one way, then rotate the brush and go the other way, watching only the outer edge you want clean [IX 5:43–6:44].
  - Rehearse the motion in the air first, then strike once [IX 7:14].
- **Twist:** Ian Roberts and Helen Van Wyk twist the brush during a stroke to vary the mark [IR 6:51] [HVW 48:39]. Carder twists and rolls the brush for abstract texture [DMP-B 2:02].
- **Curves (Chinese brush):** a sharp corner is made by lifting the brush slightly before changing direction. A rounded curve is made without lifting, turning onto the side [YTA2 3:08–3:39]. When drawing loops, the thumb moves up and down the handle [YTA1 7:57].

## 12. Push vs pull

- **Pull:** the normal stroke. The handle leans back over the finished part of the mark and the bristles trail behind it.
- **Push, Bob Ross fan brush** [BR 8:14–9:15]:
  - Pushing up on the handle bends the bristles and gives spiky pine needles, grass and bushes.
  - The bristles are never rotated; only the direction of push changes. Downward strokes for drooping boughs, pushing up for upturned ones.
- **Push, Kevin Hill:** clean fan brush, push the paint upward for grass [KH 6:44].
- **Chinese "reverse" (hidden tip) stroke:** the tip touches first and the body follows, going against the usual direction (bottom to top, right to left) [YTA1 3:06–3:40].
- **Chinese drag stroke:** the brush is inclined, the tip trails behind the direction of travel, and the brush may be rotated while dragging [YTA1 5:18–5:51].

## 13. Sumi-e / Chinese brush: pressure and speed strokes

- **Three variables:** speed, pressure and direction [YTA2 0:00]. Part 1 names speed, pressure and rotation [YTA1 1:03].
- **Speed:** with the same brush and ink, a fast stroke is lighter and a slow stroke darker [YTA2 0:32]. Relax the wrist and don't press hard [YTA2 1:03]. Watercolour agrees: a slow stroke lets the paint settle more [CW 9:23].
- **Pressure in thirds:** the top third of the hair is light, the whole head heavy. Heavy is darker and well-defined; light is fainter with blurry edges [YTA2 1:34–2:36].
- **Grip:** two fingers on one side, two on the other, thumb holding them. Not too tight, not too loose. Brush upright [JB 0:34–1:04].
- **Named strokes:**
  - **Centre / upright (zhongfeng):** handle perpendicular, push, wrist supporting. Gives an even, round line [JB 2:05] [YTA1 2:34].
  - **Tip only:** little force, gives a fine line [JB 2:35].
  - **Side (oblique):**
    - Belly of the brush loaded, the handle slanted, travelling up and to the right [YTA1 3:06].
    - One edge comes out smooth and the other serrated [YTA1 3:06].
    - Joy Brush: push the side down [JB 3:08].
  - **Exposed tip:** lift gradually while painting, for flexible, elegant lines [YTA1 4:46].
  - **Hidden tip:** start with a turn so the tip is hidden; a "powerful" stroke used in calligraphy [YTA1 4:14].
  - **Split / scattered brush:** spread or twist the hairs on the paper so they separate, then paint in any direction, for fur and texture. An old brush with less water works best [JB 3:38] [YTA1 4:46–5:18].
  - **"Wrap" (texture) strokes:** short upright strokes repeated with rhythm give jagged edges, for trees, rocks and clothing [YTA2 4:10].
  - **Scrub:** the same but with no white gaps, for soft forms such as clouds [YTA2 5:11].
  - **Outline strokes:** upright brush, lift-press-lift, fluid [YTA2 6:15].
- **Five ink tones** from dry-dark to wet-pale. Control water by touching the brush to folded rice paper [JB 4:40–6:43].
- **Fallback (Domestika article, Flor Kaneshiro, not a transcript):**
  - Press lightly, then harder, until the whole tip is on the paper. Then slide; less pressure gives a finer line.
  - Practise horizontals, then verticals both up and down, then vary the rhythm for waves.
- **Fallback (chapters only):**
  - Koshu (Domestika) names five techniques: chokujitsu, sokuhitsu, warifude (split brush), sakiguma and motoguma (graded loading, tip-dark and base-dark).
  - Larkin Green's bamboo lesson: load water first, then ink; a side "bone" stroke with graded ink; one exhale per stroke.

## 14. Other named strokes

- **Fan-brush "Z" tree** [BR 5:42–6:42]:
  - Tap in a centre line.
  - Start at the top with just the corner of the brush barely touching.
  - Zigzag side to side, widening as you go down.
  - Keep the bristles horizontal with no tipping or rotation; tipping makes "sad bird wing" boughs.
- **Bob Ross clouds** [BR 1:35]:
  - Fan brush, heavy load, little interlocking "C" shapes.
  - Keep moving: grinding in one spot gives a grey cotton ball.
  - Wispy clouds: sweep back and forth (the "cradle stroke") [BR 3:38].
  - Thin paint sticks to thick paint, so a touch of liquid white helps paint come off the brush [BR 2:06].
- **Tilt-and-flick (watercolour)** [IX 12:18]: tilt the brush sideways and flick down fast. Gives a square top and a tapered bottom, for windows and columns.
- **Full-pressure drag** [IX 10:47–11:47]: press the round down so its side fibres engage, and drag. Gives broken, textured edges for rocks and water. Change angle stroke to stroke to suggest facets.
- **Deft, broken line** [IX 13:18–14:21]: for branches and ripples, vary the pressure and let the line break in places rather than tracing it continuously.
- **Make it, break it, make it** (Van Wyk) [HVW 37:43–39:02]: lay a highlight, break it into its surroundings, lay it again. Final highlights are left untouched.
- **Load low and pop it on** (Van Wyk) [HVW 26:50]: keep the paint near the tip so the stroke is clean. The more you push a stroke, the thinner it gets [HVW 26:14].
- **Scrub-in toning** (Will Kemp) [WK2 3:29–4:30]: wet decorator's brush (1.5 in), scrub thin paint in, then go over it all in one direction with the brush angled low.

---

## Numbers recorded

| Value | What | Source |
|---|---|---|
| 3 strokes | Max strokes before reloading | FF-PN 12:46, FF-B 6:15 |
| 3–5 strokes | Strokes before reloading | FF-E 3:42 |
| ~3 strokes | Strokes until a smeared pile changes the brush colour | DMP-L 3:10 |
| 90° | Typical beginner handle angle; teachers suggest acute or obtuse too | FF-H 0:32, 3:10 |
| 45° | Watercolour hold for thick-to-thin with heavy pressure | EmJ 12:52 |
| 90° / 45° / side | Three holds: thin line / taper / blend | EmJ 10:49–15:24 |
| thirds of hair length | Pressure scale: top third light, whole head heavy | YTA2 1:34 |
| ½ pressure | Stiff brush, long thin line, so the paint lasts | IX 15:22 |
| 1 brush length | Hand to canvas, holding the end of the handle | CL 5:36 |
| ~18 in | Length of Lang's long-handled brush; she steps 1–2 paces closer for side strokes | CL 16:52 |
| 5/8 in | Width of Lang's long comber | CL 7:08 |
| ~7 ft | Distance to judge brush texture from | DMP-B 2:33 |
| 2" / 1" / 3/4" / 1/4" | Bob Ross / Kevin Hill brush sizes for sky, trees, rocks, ridges | KH, BR |
| size 2–4 and 10–12 flats | Beginner set | FF-E 13:01 |
| 1.5 in | Decorator's brush for toning | WK2 3:29 |
| 3, 8 swipes, puddle | Watercolour activation: more swipes give a darker colour | EmJ 6:09–7:44 |

## Where teachers disagree

1. **Blending with a dry brush:**
   - For: Bob Ross, Kevin Hill, Will Kemp, EmJ.
   - Against: Farges, after Harold Speed. Blend only with a brush loaded with the in-between tone, otherwise the colours go dull.
   - Carder rejects both smooth and stippled blending in favour of irregular twisting and rolling.
2. **Dabbing:**
   - Kevin Hill uses tapping as his main foliage stroke.
   - Café Watercolor says don't dab.
   - Ina Xi allows it only when each dab should read.
   - Carder rejects stippling as a way to blend.
3. **Thick paint:** Carder levels every ridge (glare, conservation); Lang and Bob Ross build texture on purpose.
4. **Grip point:**
   - The end of the handle for most oil teachers.
   - Mid-handle for the Bob Ross instructor.
   - Near the ferrule only for detail (Farges, Café Watercolor).
5. **Pressure for "fresh" colour:** Farges says light pressure keeps the layers separate; Van Wyk starts placement with hard-pressed marks [HVW 7:47]. These fit together: hard pressure for the drawing, light pressure for the final stroke.

## Gaps

- **Lean relative to travel** is almost never stated. Only the Chinese reverse and drag strokes and the Bob Ross push strokes say whether the tip leads or trails.
- **Glaze** and **broken colour** have no physical detail from transcripts.
- **Speeds** are qualitative ("fast", "has to go fast"). Nobody gives seconds or cm/s.

---

## Videos

Transcript = fetched and read. Fragmentary = the auto-captions are missing words.

| Code | Title | Channel | URL | Transcript |
|---|---|---|---|---|
| DMP-L | Good Brush Habits and How to Load Your Brush with Paint | Draw Mix Paint (Mark Carder) | https://www.youtube.com/watch?v=QcbczGCxkA8 | yes |
| DMP-B | What Makes Good Brush Work? – Oil Painting Instruction | Draw Mix Paint (Mark Carder) | https://www.youtube.com/watch?v=gp-lY7WcqkQ | yes |
| DMP-S | Brushstroke Breakdown – Episode 1 – Kevin Sartorio | Draw Mix Paint | https://www.youtube.com/watch?v=2cKLu8lFpLU | yes (a critique; almost no mechanics) |
| FF-H | The Biggest PROBLEM Beginners have with their PAINT HANDLING and BRUSHWORK | Florent Farges – arts | https://www.youtube.com/watch?v=H9lhJvRo8_I | yes, fragmentary |
| FF-PN | Brushwork and Palette Ideas All Artists Should Know – Positive vs Negative Brushstroke | Florent Farges – arts | https://www.youtube.com/watch?v=JogDMAXcIH4 | yes |
| FF-B | Oil painting techniques: Blending and brushwork | Florent Farges – arts | https://www.youtube.com/watch?v=fXopUOKVaHA | yes |
| FF-E | This EASY Brushwork Exercise is a Real Game Changer for Painters | Florent Farges – arts | https://www.youtube.com/watch?v=j2tdNl8jZFo | yes, fragmentary |
| CL | Brush Handling Techniques for Oil Painting | Chelsea Lang | https://www.youtube.com/watch?v=YdhxgVMntvQ | yes |
| HVW | Oil Painting Brush Techniques: Expert Tips for Beginners | Helen Van Wyk | https://www.youtube.com/watch?v=DGGy6DvbXu8 | yes, fragmentary |
| PC | Oil Painting Brushes – A Simple Guide | Paint Coach | https://www.youtube.com/watch?v=_rRvMO55690 | yes (brush types only) |
| BR | Fan Brush Tips with CRI Doug Hallgren | Bob Ross | https://www.youtube.com/watch?v=ZTHTDzAPAQ0 | yes |
| KH | Are you using your brushes WRONG? Art Brush Secrets | KevinOilPainting (Kevin Hill) | https://www.youtube.com/watch?v=aWy3QvsRK-Q | yes |
| IR | 4 Tips for More Bold, Confident Brushwork | Ian Roberts | https://www.youtube.com/watch?v=6jimBPuxBhw | yes, fragmentary |
| IR2 | Focusing on Brushwork When We Paint | Ian Roberts | https://www.youtube.com/watch?v=HoAusMJpZWc | yes, fragmentary |
| WK | How to choose acrylic paint brushes | Will Kemp Art School | https://www.youtube.com/watch?v=HGBopQgEGy8 | yes |
| WK2 | How to Loosen up your Acrylics – Impressionistic Apple (Part 1 of 2) | Will Kemp Art School | https://www.youtube.com/watch?v=fTcLuUW-A_E | yes (mostly drawing; toning stroke only) |
| EmJ | Watercolour DRILLS – How To Properly Load And Hold Your Paint Brush | Emma Jane Lefebvre (EmJ Watercolour Studio) | https://www.youtube.com/watch?v=3o47BD-0RL0 | yes |
| IX | These 10 Brush Strokes Changed My Life! Loose Watercolor Brushwork | Ina Xi Watercolor | https://www.youtube.com/watch?v=U0nZ1XxT5uo | yes |
| CW | Watercolor Brushstrokes Guide – get the most out of your brushes | Café Watercolor (Eric Yi Lin) | https://www.youtube.com/watch?v=lPSQsQGAf80 | yes, fragmentary |
| YTA1 | Chinese Brush Painting Basic Strokes Part 1 | Yang Travel Art | https://www.youtube.com/watch?v=VPj-P9OKm74 | yes (captions garble some stroke names) |
| YTA2 | Chinese Painting Basic Strokes Part 2: How to Use Your Brush | Yang Travel Art | https://www.youtube.com/watch?v=Tv3Bdhmrv-o | yes |
| JB | Chinese Brush Painting Basic Brush Strokes explained | Joy Brush | https://www.youtube.com/watch?v=SsLr38H5VYQ | yes |
| – | The 4 Types of Edges in Painting | Proko | https://www.youtube.com/watch?v=zpSlGmbUB08 | yes, but it is about edges in form, not brush mechanics; not used |
| – | Brush Strokes | Akif Er | https://www.youtube.com/watch?v=z_H5FYr2VAY | fetched, not used (found while searching for Marc Dalessio; not his) |
| – | Glazing – The Ultimate Secret to Make your Paintings Glow | Florent Farges – arts | https://www.youtube.com/watch?v=92HjicjGplc | **no**: blocked by YouTube; description has no technique |
| – | Quick Tip 293 – Broken Strokes | In the Studio (Dianne Mize) | https://www.youtube.com/watch?v=r8d5D0JAeKw | **no**: blocked; chapters only |
| – | The Power of IMPASTO | Malcolm Dewey | https://www.youtube.com/watch?v=nJg3Sx3h32E | **no**: blocked; description only |
| – | Introduction to Sumi-e Painting: 5 Basic Ink Techniques (Koshu) | Domestika English | https://www.youtube.com/watch?v=j8GpK0Wr5tE | **no**: blocked; chapters only |
| – | Bamboo Tutorial How to Load and Hold Your Brush (Sumi-e) | Larkin Green Studio | https://www.youtube.com/watch?v=1-AMZPS9IU0 | **no**: blocked; description only |
| – | Acrylic Painting: Dry brushing Demo | Angela Bandurka | https://www.youtube.com/watch?v=zMjjk7bn0hs | **no**: blocked |
| – | How to Glaze, Scumble, and… Glumble? | waddellwebisodes | https://www.youtube.com/watch?v=ZdfAR6oeylM | **no**: subtitles disabled |

**Written fallback used:** Flor Kaneshiro, "Tutorial Illustration: Japanese brushstrokes with Sumi-e technique", Domestika blog: https://www.domestika.org/en/blog/12976-tutorial-illustration-japanese-brushstrokes-with-sumi-e-technique

**Not found:**
- **Marc Dalessio:** no brush-handling video turned up in YouTube search; only "minute painting" clips and long demos.
- **Proko:** its brushwork videos are about digital painting.
