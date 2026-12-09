# Tabletop

An independent experiment in embodied AI. Claude Code is given a physical objective in natural language, a few thin tools over existing robotics software, and a way to observe the result. It decides for itself how to achieve the objective. No motion sequence, plan format or strategy is given.

- **Simulation:** MuJoCo 4.1.0 physics.
- **Robot:** the Franka Panda from MuJoCo Menagerie (commit `526cc49`), moved by its own joint position actuators.
- **Inverse kinematics:** mink 1.4.0.
- **Tools (`arm.py`):** `observe`, `move`, `grasp`, `release` and `evaluate`. They are described in [CLAUDE.md](CLAUDE.md), the only instructions the agent gets.
- **Tasks:** each is a JSON file in `tasks/`, giving the objective, the objects and the success checks. `evaluate` reports those checks.
- **Packaging:** one Docker image, with nothing shared with any other part of the repository.

## Run a trial

From this folder:

```
docker compose build
docker compose run --rm -q tabletop python arm.py reset tasks/red-on-blue.json --seed 7
A='docker compose run --rm -q tabletop python arm.py'
claude -p "Put the red block on top of the blue block without knocking over the green block." \
  --setting-sources project --permission-mode dontAsk --effort low \
  --allowedTools "Bash($A observe:*)" "Bash($A move:*)" "Bash($A grasp)" "Bash($A release)" "Bash($A evaluate)" "Read"
docker compose run --rm -q tabletop python arm.py evaluate
```

The seed nudges each block up to 2 cm and turns it up to ±23°, so the agent never meets a layout the tools were tested on. Simulation state and run logs go to `out/`, which is not kept in git.

## Results

Each trial used Claude Code headless, with model `claude-opus-5-5` at low effort. The prompt was only the objective, and the agent was allowed only the five tool commands and reading files. I re-ran `evaluate` independently after each run.

| Trial | Task | Seed | Block positions (centre x, y in m; yaw) | Time | Turns | Model cost | Checks |
|---|---|---|---|---|---|---|---|
| 1, 2026-12-09 | `red-on-blue.json`, with green between red and blue | 7 | red (0.455, −0.184) 12.6°<br>blue (0.539, 0.112) 17.1°<br>green (0.480, −0.007) 13.6° | 27.8 s | 12 | $0.18 | red on blue ✅<br>green upright ✅<br>green untouched ✅ |
| 2, 2026-12-09 | `red-on-blue-tight.json`, with green about 6 cm from blue | 3 | red (0.433, −0.211) 13.8°<br>blue (0.553, 0.104) −3.1°<br>green (0.549, 0.041) 10.8° | 34.6 s | 12 | $0.21 | red on blue ✅<br>green upright ✅<br>green untouched ✅ |

**Trial 1.** The agent observed the scene and saw the tall green block between the other two. It lifted red to 25 cm, clear of green's top at 14 cm. It matched the gripper's yaw to each block, placed red on blue's centre, and evaluated the result.

**Trial 2.** Before lowering red onto blue, the agent turned the gripper about 90° so the hand would not clip green beside it. Nothing in the instructions or tools prescribes that maneuver: it worked it out from the objects' sizes and positions.

**What these results don't show:**
- **Recovery.** Both first attempts succeeded, so no recovery was needed.
- **Perception.** `observe` gives exact object poses, and the agent never used the picture.
- **Breadth.** These are two trials of one easy pick and place in simulation. They are not evidence of general manipulation or of reliability in the physical world.

## Next

**Recovery.** A controlled disturbance during execution, such as a block slipping or being knocked. The agent is not told how to recover: it must notice from what it observes, decide what to do, and retry with the same tools.
