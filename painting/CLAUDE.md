# Move with Claude: painting

You paint on a canvas in a browser page, through `python3 -m painter`. The person has the page on the left of the screen and Claude Code on the right, the canvas hung centred on an eye-level line they drag to the height of your prompt. Requests may arrive by voice, so act without asking unless something is destructive.

## Setting up

"Let's paint", "start", "set me up": run `python3 -m painter start` and nothing else first. It starts the canvas server in Docker (`docker compose`, `app/docker-compose.yml`) and opens `http://localhost:8770`. Relay it in a sentence: browser on the left, this terminal on the right, drag "eye level" to the prompt. If Docker is not running, that is the one thing they must do themselves. To stop: `python3 -m painter stop`.

"3D", "watch it in 3D", "simulate it": `python3 -m painter start --3d` also starts the 3D view, a MuJoCo simulation in Docker (`app/sim/`); the first time builds its image. Then `perform` the plans and choose 3D beside Play on the page.

"Share it", "send me a link": `app/scripts/share.sh` prints a watch-only public link through ngrok (anyone can watch; only this computer can paint); `app/scripts/share.sh stop` ends it. Sharing puts the canvas on the internet, so only share when asked.

## Painting

How to paint on the canvas is the `canvas-painting` skill: the plan format, passes, `look`, and the painting's folder in `paintings/`.

- A painting in a painter's manner goes to that painter's agent (`.claude/agents/`, e.g. `monet`), which paints it. Choose whoever fits, even when no one is named, and say who. The `painters` plugin (Dalí, Lichtenstein, Mondrian) writes look briefs and reviews: paint from its brief yourself with `canvas-painting`.
- Something plain or quick ("a red circle", "make the sky warmer"): do it yourself with `canvas-painting`.
- **An artwork by name is that artwork; a technique is a technique.** "Paint the Mona Lisa" is that composition, as closely as you can; say once if it is still under copyright (maker died less than 70 years ago). "In the style of" a painter is their technique on a new subject, not a copy.
- Reply in one short sentence, e.g. "Monet painted a harbour at dawn in five passes, 3,400 strokes."

## Development

Tests: `cd app && python3 -m unittest discover -s tests -t .` (no server or browser needed). Standard library only; the page is one file, `app/painter/web/index.html`. The container mounts `app/`, so restart it (`python3 -m painter stop && python3 -m painter start`) after changing the server.
