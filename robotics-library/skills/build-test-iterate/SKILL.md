---
# Provenance, kept out of what the model reads: distilled from the transcripts of 4 YouTube videos by Stuff Made Here, James Bruton and Skyentific (December 2026); paraphrased, sources in the research notes.
name: build-test-iterate
description: The practitioner's loop for getting a robot to do a physical task, on real hardware or in simulation (MuJoCo, Isaac Sim) - define success measurably, break the task down, find and test the riskiest part first, build the cheapest test that could fail, measure the real world instead of trusting the model, fit the simulator to recordings, diagnose failures, change one thing at a time, and decide when to stop tuning and change the approach. Use when starting a robot project or experiment, when a task that is easy for people keeps failing on a robot, when a simulation does not match reality, when integration breaks parts that worked alone, when tuning has stalled, or when deciding whether to abandon an approach.
research:
  - research/build-and-iterate.md
---

# Build, test, iterate

A robot task that takes a person two seconds usually hides half a dozen separate engineering problems. Expert makers get through them with the same loop: say what success is, find the part most likely to kill the project, test it as cheaply as possible, look hard at how it fails, change one thing, repeat, and know when the plan itself is wrong. This works the same for a bench prototype and for an agent running experiments in MuJoCo.

## 1. Define success before you build

- Write the constraints down first (size, power, cost, "no electronics", "must run on the real arm", time budget). They decide which designs are even allowed, and self-imposed constraints are often what makes a task hard. Question each one before accepting it.
- State success as an observable outcome of the task, not of the mechanism: "egg in the bowl, no shell, clean hands", "ball in the hole", "brush mark lands within X of the target". Pick the measurement and the number before the first trial.
- Build a ladder of test cases that get harder on purpose, each adding one new ability: straight shot, then precision (narrow path), then model knowledge (curved surface), then the two stacked. Errors compound when sensitive stages are chained, so the stacked case is the last thing to pass, not the first thing to try.
- Measure success as a rate over many trials, not one good run. One success on a sensitive case is a demo, not a capability. Say plainly when a target is unreliable.
- Include the real user in the definition. A device that works but is huge, complicated and fiddly can still score low with the person who has to use it.

## 2. Break the task down: why easy is hard

List every sub-skill a person does without noticing. For cracking an egg: hold an irregular, slippery object of varying size; mark where it should break; strike exactly there; tear the inner membrane; empty it; get rid of the shell. Each line is its own problem.

Look for these usual sources of difficulty:

| Source | What it looks like | What to do |
|---|---|---|
| Variation between objects | Every egg, part or surface is a little different | Design and test across the range, not on one sample |
| Hidden properties | A membrane, friction, compliance you did not know was there | Probe it by hand before designing around it |
| Contact physics that "looks simple" | Bounces with spin, sliding, climbing a wall | Simulate it with a real physics engine; do not hand-code geometry |
| Sequencing | Steps that must happen in order and only when needed | Keep steps independently controllable; one shared driver forces fixed timing |
| Scale | What works small fails large (mass, stiffness, dynamics) | Re-prove at each scale; never assume tuning carries over |
| Chaos | Tiny input changes give very different outcomes | Measure the spread; you may only be able to improve odds |

## 3. Attack the riskiest part first

- Rank sub-problems by risk (how likely it is that no solution exists), not by size of work. A hard but well-understood part (a complex linkage, a lot of code) can wait; an unknown (can we hold it at all?) cannot.
- Prove the physical principle by hand or with a crude rig before designing a device. Score an egg on a lathe and snap it; push a probe across the surface; move the arm by hand and watch the joint readings.
- Test the risky subsystem alone, with everything else done by hand. If grippers must tear the membrane, crack the egg by hand and test only the grippers.
- Once the risky part works, freeze it and design the rest backwards from it.
- If you cannot yet afford or build the right part, test the principle with stand-ins (a hand-opened valve, a foot pump, a scripted target) and be clear about what the stand-in can and cannot tell you.

## 4. The cheapest test that could fail

- Prefer the fastest process for anything likely to change: 3D printing, waterjet, quick scripts, small sim scenes. Save machining, careful cabling and clean code for what has stopped changing.
- A hack-job prototype that answers one question is worth more than a clean design that answers none. Make it ugly, learn, then redesign.
- Every test should be able to fail in a way you will notice. If you cannot say what a failing result looks like, the test is not designed yet.
- In simulation, start with the smallest script that exercises one thing (open and close the gripper; move one joint), then a target-following task, then the full task. Running the robot in simulation before building it is cheap and catches design problems early.
- Build fixtures and rigs to measure what you cannot see directly: hold a part still and record its motion to find a hidden offset or centre of rotation; add a trigger so the recorder captures only intended data.
- Sample only as finely as the thing you measure varies. The worst curvature of a surface sets how coarse a measurement grid can be.

## 5. Measure the world; do not trust the design file

- CAD is what you meant to build, not what you built. Measure the real geometry (scan, probe, touch off) and load that into the simulator. Expect it not to be flat, square or where the drawing says.
- Check frames before anything else. If the simulated robot or tool is even slightly offset or tilted from reality, every downstream result is wrong. Put a few fixed reference markers or features in the scene and re-align sim to reality at the start of every session; temperature alone can move cameras and stands enough to matter.
- A robot model that looks right can still be physically wrong. Joints and axes are the easy part; masses, inertias and centres of mass take far longer and are often left as guesses. Know which values are guesses.
- Inspect the model before controlling it: fix the base, move every joint through its range, then compare commanded and observed joint positions (a gain or tracking test). If they diverge, suspect wrong link masses, torque limits too low, or motion faster than the actuators can follow.
- Instrument the real robot while it runs: read back joint positions and temperatures every cycle and log them, so you can stop before damage and so failures have data. Add cooling or margin where you expect heat, then check whether it was needed.
- Use the same frames, units and logging in sim and on hardware so traces can be overlaid. Tools: MuJoCo or Isaac Sim for the model; Rerun for overlaying traces; LeRobot dataset format if recordings will be reused.

## 6. Fit the simulation to reality

- Validate by replay: drive the simulation with a recorded real action and compare the simulated outcome with the recorded real outcome. If they disagree, the simulator is not yet a valid test rig, whatever it looks like.
- Identify which parameters matter (friction, restitution, damping, mass). Exhaustive grids explode quickly (a handful of parameters at 100 values each is out of reach), so use a stochastic or gradient-free optimiser, or tune by hand.
- Check the error metric against the trivial solution. A "distance from the real path" score can be won by an object that barely moves. Score "do nothing" first; if it scores well, fix the metric.
- If automated fitting stalls, build a fast interactive loop: change one parameter, rerun, plot. A person or agent who understands what each parameter does can often get there in far fewer runs than a blind optimiser.
- If deciding at run time is too slow, precompute: simulate the whole space of actions ahead of time, store the ones that succeed, then match the live situation to the nearest stored case.

## 7. Integrate, then expect it to break

- Assume integration fails even when every part passed alone. Budget time for it.
- After any change, retest the neighbours. A stronger gripper can break the ejector that worked last week.
- Check every direction and sign explicitly at integration: rotation senses, joint signs, frame handedness, gear reversals. A ticked checklist item is not a check; run it.
- Be wary of parts doing double duty (a shaft that is also a pivot, one motor sequencing many steps). They save space now and cost redesigns later.
- A failure you saw once and hoped to tune away will come back. Write it down and fix it or design around it.

## 8. Diagnose before you fix

1. Reproduce it. Note whether the miss is random or repeatable.
2. Repeatable errors point to a systematic cause (frame offset, calibration drift, wrong parameter, wrong sign); random spread points to noise, sensitivity or chaos.
3. Look at the failure directly: slow-motion video, logged traces, the sim replay of the same action side by side with reality.
4. Bracket the parameter: too little, too much, then in between (a blade too dull to mark, too sharp and tearing, then right).
5. Ask whether the limit is tuning or structure. If every value of a parameter fails the same way, the mechanism or method is the problem.
6. Change one thing, rerun the same test set, compare against the recorded baseline.

Common failure modes makers report:

| Symptom | Likely cause |
|---|---|
| Sim and reality disagree badly | Unfitted friction/contact parameters, or wrong measured geometry |
| Consistent miss in one direction | Frame misalignment or drift (thermal, knocked sensors) |
| Commanded and observed joints diverge | Wrong masses, torque limits too low, moving too fast |
| Optimiser returns an absurd but "good" result | Metric rewards a trivial solution |
| Jamming under load | Tolerances and friction at integration; small design changes add up |
| Works small, fails when scaled up | Mass, flex and dynamics changed; controller gains no longer fit |
| Slow, jerky or inaccurate control | Communication lag, low numeric precision, slow controller |
| Grip slips under torque | Compliance in the wrong direction; stiffen that direction only |

## 9. When to change the approach

Stop tuning and change the design when:

- every value of the parameter you are tuning fails the same way (structural limit: make it stiff in the direction that matters, flexible where it must be);
- the architecture forces behaviour you do not want (one crank running every step whether needed or not): change the architecture even if most parts must be remade;
- a stand-in or shortcut has become the bottleneck (slow buses, weak actuators, guessed inertias);
- the approach only worked at a smaller scale or easier case and does not transfer.

When you do change it, keep what is proven. Dropping a working element while changing others is a common way to make the next version worse.

Call a prototype done when it proves the concept and the success test passes at the rate you set. Then write down what the next iteration would fix, instead of doing it now. Experience shortens the loop: makers who have built many versions get more things right first time because they know which mechanisms work, so record what worked and why.

## Checklist per iteration

- [ ] Success test and number written down; test ladder defined
- [ ] Riskiest unknown named; this iteration targets it
- [ ] Cheapest test that could fail; what failure looks like is stated
- [ ] Real geometry measured; frames aligned; model values that are guesses listed
- [ ] Sim validated by replaying a real recording (if sim is used)
- [ ] One change made; same tests rerun; result logged against baseline
- [ ] Neighbouring subsystems retested
- [ ] Decision recorded: keep tuning, change design, or stop
