# Tabletop

An independent experiment in embodied AI. Claude Code is given a physical objective in natural language, a few thin tools over existing robotics software, and a way to observe the result. It decides for itself how to achieve the objective. No motion sequence, plan format or strategy is given.

- **Simulation:** MuJoCo 4.1.0 physics.
- **Robot:** the Franka Panda from MuJoCo Menagerie (commit `526cc49`), moved by its own joint position actuators.
- **Inverse kinematics:** mink 1.4.0.
- **Tools (`arm.py`):** `observe`, `move`, `grasp`, `release` and `evaluate`. They are described in [CLAUDE.md](CLAUDE.md), the only instructions the agent gets.
- **Tasks:** each is a JSON file in `tasks/`, giving the objective, the objects and the success checks. `evaluate` reports those checks.
- **Packaging:** plain Python scripts in a local virtual environment, made by `setup.sh` with pinned versions. Nothing is shared with any other part of the repository.

## Run a trial

From this folder:

```
./setup.sh                                    # once: .venv/ and the Panda model in .menagerie/
./trial.sh tasks/red-on-blue.json 7 my-trial
```

`trial.sh` does the whole trial:
1. It resets the task.
2. It runs `claude -p` with only the objective, at low effort, allowed only the five tool commands and reading files.
3. It evaluates the result.

The seed nudges each block up to 2 cm and turns it up to ±23°, so the agent never meets a layout the tools were tested on.

Everything is kept in `out/runs/<name>/`:
- **`bodies/`:** every raw model request and response, exactly as Claude Code sent and received them. Claude Code's built-in `OTEL_LOG_RAW_API_BODIES` writes them, and `index.jsonl` pairs each request with its response. Each response holds its usage: input, output, cache reads, and cache writes for 5 minutes and 1 hour.
- **`stream.jsonl`:** the message stream. Its last line has Claude Code's total time, turns and cost.
- **`start.json` and `end.json`, plus `end.png`:** the world at the start and the end.
- **`evaluate.json`:** the success checks.

`out/` is not kept in git: the logged bodies include the full system prompt, which carries details of the machine it ran on.

Two options in a task file change the experiment:
- `"disturbance": {"slip_at": 0.35}` makes the grip fail once, 35% of the way along the first carry of more than 10 cm. The fingers open for a quarter of a second, then close on nothing. The agent is not told.
- `"sense": "camera"` gives object sizes but no positions. The agent must work from the picture: two views over a floor of 5 cm squares.

## Results

Each trial used Claude Code headless, with model `claude-opus-5-5` at low effort. The prompt was only the objective, and the agent was allowed only the five tool commands and reading files. I re-ran `evaluate` independently after each run.

| Trial | Task | Seed | Block positions (centre x, y in m; yaw) | Time | Turns | Model cost | Checks |
|---|---|---|---|---|---|---|---|
| 1, 2026-12-09 | `red-on-blue.json`, with green between red and blue | 7 | red (0.455, −0.184) 12.6°<br>blue (0.539, 0.112) 17.1°<br>green (0.480, −0.007) 13.6° | 27.8 s | 12 | $0.18 | red on blue ✅<br>green upright ✅<br>green untouched ✅ |
| 2, 2026-12-09 | `red-on-blue-tight.json`, with green about 6 cm from blue | 3 | red (0.433, −0.211) 13.8°<br>blue (0.553, 0.104) −3.1°<br>green (0.549, 0.041) 10.8° | 34.6 s | 12 | $0.21 | red on blue ✅<br>green upright ✅<br>green untouched ✅ |

**Trial 1.** The agent observed the scene and saw the tall green block between the other two. It lifted red to 25 cm, clear of green's top at 14 cm. It matched the gripper's yaw to each block, placed red on blue's centre, and evaluated the result.

**Trial 2.** Before lowering red onto blue, the agent turned the gripper about 90° so the hand would not clip green beside it. Nothing in the instructions or tools prescribes that maneuver: it worked it out from the objects' sizes and positions.

**Trials 3 and 4:**

| Trial | Task | Seed | Block positions (centre x, y in m; yaw) | Time | Turns | Model cost | Checks |
|---|---|---|---|---|---|---|---|
| 3, 2026-12-09 | `red-on-blue-slip.json`, with green off the carry path and the grip slipping once | 5 | red (0.462, −0.188) 0.7°<br>blue (0.541, 0.102) −5.3°<br>green (0.376, 0.132) −20.7° | 52.8 s | 19 | $0.26 | red on blue ✅<br>green upright ✅<br>green untouched ✅ |
| 4, 2026-12-09 | `red-on-blue-camera.json`, the trial 1 layout, camera only | 7 | as trial 1 | 176.4 s | 29 | $0.51 | red on blue ❌<br>green upright ❌<br>green untouched ✅ |

**Trial 3: recovery.** Red slipped from the grip a third of the way across. The `move` reported:
- red had moved 213 mm;
- the fingers had closed to nothing;
- nothing was held.

The agent said "The red block slipped out of the grip on the way over" and observed where red had landed. It re-grasped red, carried it lower (10 cm rather than 20) and placed it. Every check passed. It did not know the slip was injected, so it guessed at a cause: turning the gripper while carrying.

**Trial 4: perception from the picture, a failure.**
1. The agent's first estimate of red's position was about 5 cm off. The arm hid the blocks in the overhead view until the agent moved it aside.
2. It caught red by a corner twice, and red slipped out both times.
3. Once it went down with the fingers still closed and pushed red.
4. Green ended up knocked over. The arm never touched it, so a falling or pushed red probably did.

The agent stopped and reported the failure honestly, with a sound account of what went wrong and what it would change. The camera, not the reasoning, is now the weak link: these tools give it no way to locate a block more precisely than it can from the picture.

The raw request and response bodies for trials 3 and 4 are in `out/runs/slip5/` and `out/runs/camera7/`, outside git. Trials 1 and 2 ran before logging was added.

**What these results don't show:**
- **Repeatability.** There is one trial of each condition.
- **Breadth.** Every trial is the same easy pick and place in simulation. They are not evidence of general manipulation or of reliability in the physical world.

## Docker versus plain scripts (2026-12-09)

Trials 1 to 4 ran each command in a Docker container. Since then, the tools run as plain scripts in a local virtual environment. Both were measured on an Apple M1 Pro.

**Eleven commands** (reset, a scripted pick and place, one picture, evaluate):

| | Docker | Plain scripts |
|---|---|---|
| Typical command | 1.6–2.2 s | 0.7–0.9 s |
| `observe --image` (rendering) | 3.3 s | 3.4 s |
| All eleven | 21.5 s | 12.0 s |

**A whole trial,** on trial 1's task and seed:

| | Docker (trial 1) | Plain scripts |
|---|---|---|
| Turns | 12 | 12 |
| Total time | 27.8 s | 21.6 s |
| Model time | 11.6 s | 13.7 s |
| Tool time and the rest | 16.2 s | 7.9 s |
| Model cost | $0.18 | $0.18 |
| Checks | all pass | all pass |

The container start-up was about 0.9 s on every command. Dropping it halves the time spent outside the model. What is left per command is mostly loading MuJoCo and mink, and building the model. Model time varies from run to run by a few seconds.

## Next

- **Repeat trials 3 and 4 on more seeds,** to measure how often each succeeds.
- **Help the camera with an existing open-source tool,** without giving away the answer. For example, an off-the-shelf object detector, or a calibrated camera so a pixel can be turned into a position on the table.
