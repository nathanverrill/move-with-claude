#!/bin/sh
# Share the canvas through ngrok as a watch-only public link (the server refuses changes that come
# through a tunnel). Needs ngrok installed and signed in.
#   scripts/share.sh        start sharing, or show the link if already sharing
#   scripts/share.sh stop
if [ "$1" = stop ]; then
  pkill -f "ngrok http 8770" && echo "Stopped sharing." || echo "Not sharing."
  exit 0
fi
pgrep -f "ngrok http 8770" >/dev/null || nohup ngrok http 8770 >/dev/null 2>&1 &
for _ in 1 2 3 4 5 6 7 8 9 10; do
  link=$(curl -s localhost:4040/api/tunnels | python3 -c 'import json,sys; print(json.load(sys.stdin)["tunnels"][0]["public_url"])' 2>/dev/null) && break
  sleep 1
done
[ -n "$link" ] && echo "Sharing (watch only): $link" || { echo "ngrok did not start: run 'ngrok http 8770' to see why."; exit 1; }
