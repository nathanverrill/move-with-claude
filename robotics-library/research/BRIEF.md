# Brief for the research agents (kept with the research it produced)

Goal: a library of Claude Code agents and skills for robotics and embodied AI, distilled from what the best robot makers and researchers say in their YouTube videos. You read a set of transcripts and write (1) research notes and (2) a first draft of one or two skills. The person running the project wants practical know-how a robotics agent can act on, not summaries of videos.

## Inputs

Transcripts: /Users/nathanverrill/move-with-claude/robotics-library/out/transcripts/<CODE>.txt (first line: code, maker, title, URL; then "[m:ss] text" lines; auto-captions, so expect missing or wrong words). Video list: research/videos.tsv.

## Output 1: research notes, research/<theme>.md

- Open with one paragraph: what was gathered (the codes and makers), when (December 2026), how (transcripts via youtube-transcript-api 1.2.2), that raw transcripts are not kept (copyright), and that everything is paraphrased.
- Organise by topic, not by video. Each point is a concrete, actionable claim: a method, a number, a failure and its fix, a design choice and the reason given. Cite every point as [CODE m:ss]. Where makers disagree, say so. Mark anything uncertain from garbled captions.
- Paraphrase. At most ONE direct quote per video, under 15 words, in quotation marks. Never reproduce long passages.
- End with the video list: code, maker, title, URL.

## Output 2: skill draft(s), skills/<name>/SKILL.md

Format, exactly like this front matter:
```
---
# Provenance, kept out of what the model reads: distilled from the transcripts of <N> YouTube videos by <makers> (December 2026); paraphrased, sources in the research notes.
name: <kebab-case>
description: <what it covers, then "Use when ..." — specific triggers>
research:
  - research/<theme>.md
---
```
Body: what a practitioner should do and why, in imperative, plain English. Short sections, tables or checklists where they help. Give numbers where sources give them; never invent numbers, and say so when sources give none. Include failure modes and how makers diagnose them. No citations in the skill body (they live in the notes), no quotes, no video-by-video narration, no names of living people as authorities (techniques, not personalities; the research notes carry the attribution). Name the open-source tools by name (LeRobot, MuJoCo, Isaac Lab, ros2_control, ODrive ...). Aim for 120 to 250 lines. It must also make sense to an agent working in simulation (MuJoCo) as well as on real hardware.

## Rules

- Write only the files named in your assignment. Do not edit anything else, do not run git, do not install anything.
- No new web research: work from the transcripts. If a transcript is too garbled to use, say so in the notes.
- End your reply with: files written, line counts, transcripts that were weak or unusable, and the 5 most useful findings in one line each.
