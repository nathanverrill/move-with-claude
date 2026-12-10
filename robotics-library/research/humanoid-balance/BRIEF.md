# Brief: multilingual humanoid POC, one question in four languages

Shared question: **How does a humanoid maintain balance while reaching for and manipulating an object?**

The POC tests whether research communities in different languages contribute complementary solutions to the same humanoid problem, and whether a transcribe-and-translate pipeline makes that knowledge usable by an agent. You handle one language.

## Inputs

- **Transcripts:** `/Users/nathanverrill/move-with-claude/robotics-library/out/transcripts/<CODE>.<lang>.txt`. These are Whisper `medium` transcripts in the original language, with "[m:ss] text" lines and a header giving the code, maker, title and URL.
- **Video list:** `research/videos.tsv`, rows with theme `humanoid-balance`.
- **Expect errors:** Whisper mishears technical terms, English loanwords and names. Correct the obvious ones from context, and mark any correction you are unsure of.

## Step 1: translate

Write a faithful English translation of each transcript to `out/transcripts/<CODE>.txt`. That folder is not kept in git, because the transcripts are copyrighted.
- Keep the "[m:ss]" timestamps.
- Use a header like the original's, ending "English translation by Claude of the Whisper medium <language> transcript".
- Put corrected mishearings in [brackets].
- Translate meaning, not word for word, but do not summarise.

## Step 2: findings, research/humanoid-balance/<language>.md

1. **Opening paragraph:** the sources (code, speaker or channel, and what kind of source each is: engineer's talk, interview, commentary or promotional), how they were obtained (Whisper `medium`, then translated by Claude), and how confident the translation is.
2. **The rubric.** One section each, in this order. Every point is a concrete claim, cited [CODE m:ss], and paraphrased:
   - **Centre of mass:** how it is modelled, estimated, planned or shifted, including any ZMP, capture point, centroidal momentum or LIPM talk.
   - **Foot contact:** support polygon, contact forces, ground-reaction or force control, stepping.
   - **Arm and upper-body motion:** how reaching or a load is coordinated with balance, and whole-body control or optimisation versus learned policies.
   - **Disturbances:** pushes, loads, slips, uneven ground, and how they are sensed.
   - **Recovery:** stepping, falling safely, standing up.

   Where the sources are silent on a point, say "not covered". Do not fill gaps from general knowledge.

   Tag every point with how it is known: **[shown]** when the video shows it working (on a robot, in a plot or a test), **[claimed]** when the speaker states or recommends it without showing it, **[inferred]** when it is your own reading of what they said. Never let an inference pass as something the speaker said.
3. **Engineering failures and how they were resolved:** concrete failures, their causes and their fixes, tagged the same way. These matter more than polished demonstrations.
4. **What this community emphasises:** what is distinctive about how these sources approach the problem, compared with typical English-language robotics material. Keep it short, and say so if it is weak.
5. **Videos:** a table of code, speaker or channel, title, URL, length and source type.

## Rules

- Paraphrase. Use at most one direct quote per video, under 15 words, translated. No long passages from the transcripts in the findings.
- Write only the files named here. Do not run git, install anything or search the web.
- End your reply with:
  - the files written;
  - your confidence in the translation, per video;
  - the 5 most useful findings for the shared question, one line each;
  - anything that only this language's sources contributed.
