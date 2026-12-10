#!/bin/sh
# One-time setup: a local Python environment with the pinned packages, and the Franka Panda from
# MuJoCo Menagerie at a pinned commit. Both go in gitignored folders of this part.
set -e
cd "$(dirname "$0")"
python3.14 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
MENAGERIE_COMMIT=526cc497b73413ecd990200b926be9357c6e6b26
if [ ! -d .menagerie ]; then
  git clone -q --filter=blob:none --sparse https://github.com/google-deepmind/mujoco_menagerie .menagerie
  (cd .menagerie && git sparse-checkout set franka_emika_panda && git checkout -q $MENAGERIE_COMMIT && rm -rf .git)
fi
