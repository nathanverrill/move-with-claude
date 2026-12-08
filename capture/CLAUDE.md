# Move with Claude: capture

Turns a scan from the person's iPhone into a MuJoCo model and shows it in the browser. How it works and which app to scan with: README.md.

"View my scan", "show the room": the file goes in `scans/`, then run `docker compose run -d --rm --service-ports --name capture-view capture scans/<file> --view` from `capture/` and point them to http://localhost:8772. `docker rm -f capture-view` stops it. If the file is somewhere else (Downloads, AirDrop), copy it into `scans/` first.

"Share it", "expose it": `ngrok http 8772` beside the viewer (run it in the background, read the link from http://127.0.0.1:4040/api/tunnels). Anyone with the link sees the room and can control the simulation, so only when asked; stop ngrok to end it.

"Put a robot in it", "can it reach": a scene in `scenes/` attaches the room and a robot from MuJoCo Menagerie (`/menagerie` in the image); `find_surface.py` finds the painting surface, `reach.py` tests reach and collisions with mink. See README.md.

Keep `capture.py`, `find_surface.py` and `reach.py` as glue between open-source tools. When something is missing, find a tool for it before writing code.
