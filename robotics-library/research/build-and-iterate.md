# Build and iterate: how makers take a robot project end to end

Gathered in December 2026 from the auto-caption transcripts of four YouTube videos: SMH-HARD and SMH-GOLF (Stuff Made Here: a purely mechanical egg cracker, and a motion-tracked robot putter that aims using a MuJoCo simulation), JB-WALK (James Bruton: about twelve walking-robot attempts from roughly 2004 onward, ending in the robot X and openDog projects) and SKY-SIM (Skyentific: bringing a home-built 7-DoF arm into NVIDIA Isaac Sim and driving the real arm from the simulation). Transcripts were fetched with youtube-transcript-api 1.2.2. The raw transcripts are not kept in the library (copyright), and everything below is paraphrased, with at most one short quote per video. Captions are automatic, so words are sometimes missing or wrong; uncertain readings are marked. Citations are [CODE m:ss], to the nearest caption line.

## 1. Define the task and its constraints before the mechanism

- Write the use constraints down first, because they rule designs in and out: the egg cracker had to be handheld, compact and purely mechanical, with no electronics or software [SMH-HARD 1:13]. Those self-imposed constraints are what later made it hard: sequencing scribe, hammer, dump and eject from one crank amounted to building a mechanical computer [SMH-HARD 2:54, 11:38].
- State the success test in terms of the real outcome, not the mechanism: the cracker must crack cleanly, dump the egg and get rid of the shell, so fingers stay clean [SMH-HARD 2:36]. The golf club's goal grew from aiming straight at the hole to bank shots and curved surfaces, which needed a physics model rather than geometry [SMH-GOLF 0:00, 2:04].
- Build a graded set of test cases that get harder on purpose, each testing one ability: a modular bridge system of narrowing bridges tests aiming precision; a wavy surface tests whether the model knows the physics; wavy plus a wall bounce stacks both [SMH-GOLF 13:18, 16:53, 18:23]. Stacking two sensitive stages compounds error, so the stacked case only works when calibration is right [SMH-GOLF 18:41].
- Accept that some targets are not reliably achievable and say so: the loop shot only went in at just the right speed and the maker called it completely unreliable even when aimed correctly [SMH-GOLF 23:26]. At low speed on the wavy hole he suspects chaotic behaviour that makes outcomes almost unpredictable [SMH-GOLF 17:42].

## 2. Why tasks easy for people are hard for machines

- People solve many sub-problems without noticing. Cracking an egg breaks down into: hold an irregular, slippery object of variable size by its sloped end; scribe a line; strike exactly on it; tear a strong membrane; dump; eject the shell [SMH-HARD 2:36, 3:15]. Each one became its own engineering problem.
- Variation in the objects is a core difficulty: eggs vary in shape and size and the gripper must hold them all; the cutting head's contact shape had to be tuned to work across egg shapes [SMH-HARD 3:15, 9:55].
- Hidden properties surprise you: the inner membrane held a scored and cracked egg together, so splitting needed far more torque than expected [SMH-HARD 2:16, 4:42].
- Physics that "looks simple" is not: a golf ball hitting a wall is not a mirror reflection; spin makes it climb the wall, hop and curve sideways, so a physics simulation was needed [SMH-GOLF 1:48, 2:04]. The same climbing effect made corner bounces into the loop fail [SMH-GOLF 19:44].
- Sequencing is easy in software and hard in hardware: the maker notes it took a great deal of mechanism to replace about four lines of code [SMH-HARD 13:32]. Choose the medium (code vs. mechanism) with that cost in mind.
- Scale changes the problem: in walking robots mass builds up as the robot gets bigger, a tall wooden first attempt could not lift itself, and a gyro-stabilisation scheme that worked on a small robot did not carry over to a taller one [JB-WALK 2:34, 13:52, 18:49].

## 3. Find and solve the riskiest part first

- Park the hard-but-known problems and attack the riskiest unknown first. The crank sequencing was obviously hard, but holding the egg was riskier, so it came first [SMH-HARD 3:15]. Within that, splitting the membrane with the grippers was judged the hardest part and tested before building anything else [SMH-HARD 4:14, 4:42].
- Prove the physical principle by hand before designing a device: scratch an egg on a lathe and crack it to see whether the break follows the scratch (it did, borrowing the scribe-and-snap trick from glass) [SMH-HARD 1:35, 1:57]. Then scratch and crack by hand to test only the grippers [SMH-HARD 4:14, 5:58].
- Once the risky part works, freeze it and design the rest around it (working backwards from the parts that are now fixed) [SMH-HARD 6:27].
- When an early idea depends on parts you cannot afford or make yet, test the principle with crude stand-ins: a pneumatic walker was tried with manually opened taps and a foot pump on a plastic bottle as the reservoir because solenoid valves and a compressor were too expensive [JB-WALK 6:24]. That was enough to judge the legs strong enough, not enough to walk.

## 4. Cheapest test that can fail; test rigs and fixtures

- Prefer fast processes for the parts that will change: 3D printing first, a few machined parts only where needed, waterjet or printed parts so a redesign is cheap to remake [SMH-HARD 7:13, 18:56]. Bruton credits 3D printing (and many printers at once) with everything on his channel since [JB-WALK 17:40, 23:44].
- Build a measuring rig when the thing you need to know is not directly visible. To find a probe tip's offset from its marker constellation, he held the steel ball in a fixture and recorded the constellation rotating about it; the centre of rotation is the ball [SMH-GOLF 4:26, 4:45].
- Build the rig so it records only what you mean: a pivoting set of markers acting as an optical trigger told the tracking system when to record a scan, so carrying the probe through the air did not corrupt the map; no wires needed [SMH-GOLF 4:56, 5:19].
- Sample at the resolution the signal needs, not more: the turf's worst curvature set how sparsely a grid of probe points could be measured (he names Nyquist) [SMH-GOLF 3:26, 3:47].
- Use hack-job prototypes to test a concept before investing: a syringe with air lines and a spinning seal on hollow shafts tested air ejection (and gave vacuum grip as a bonus) before a proper redesign [SMH-HARD 16:45, 17:03].
- Simulation as a test rig: getting a target-following controller running in Isaac Sim is a cheap way to try an arm; Skyentific suggests doing that before building the arm, not after as he usually does [SKY-SIM 22:28]. Start small: a script that only opens and closes the gripper in simulation, before the full follow-target task [SKY-SIM 16:37, 18:44].

## 5. Measure the real world; don't trust the CAD

- Don't use the design files as the world model when the build was imprecise: the golf holes were not made accurately, so they were measured with the motion-capture system as a 3D scanner [SMH-GOLF 2:44]. The scan showed the holes were not flat at all, which the physics engine then had to include [SMH-GOLF 5:43].
- Check that the simulation lines up with the real frame: weeks of misses were partly because the simulated club was slightly offset and tilted from reality [SMH-GOLF 14:24]. Cause found: thermal expansion of the camera tripods as the shop warmed [SMH-GOLF 14:48]. Fix: three fixed reference markers; each session the system computes the shift and rotation that re-align sim and reality, rather than re-probing everything [SMH-GOLF 15:06, 15:22].
- A robot model that "looks right" is not physically right: Skyentific's URDF had correct joints but wrong inertias, masses and centres of mass; he estimates at least a week to get them correct and started anyway [SKY-SIM 11:42]. He checks joint axes in a web URDF viewer first [SKY-SIM 11:59].
- Inspect before you control: import, confirm the base link is fixed, step through every joint in the physics inspector, then run a gain-tuning test comparing commanded and observed joint position [SKY-SIM 14:15, 14:49, 15:23]. If they diverge, the usual causes are wrong link masses or wrong joint torque limits, or moving faster than the actuators can [SKY-SIM 16:04].
- Instrument the real robot in the loop: the real arm returned joint positions and temperatures to the simulation PC on every 20 ms command (over UDP via Wi-Fi to a Jetson, with a checksum on each message), with temperatures printed every 50 iterations so the run could be stopped if anything overheated [SKY-SIM 24:15, 24:55, 25:12]. Temperature, the feared problem, turned out fine (first joint around 46, units not stated) [SKY-SIM 25:36, 28:09]. Heat sinks were added to the drivers expected to run hottest beforehand [SKY-SIM 0:32].

## 6. System identification: fit the simulation to recordings

- Validate the simulator by replay: drive a virtual club with the recorded real swing; if the sim is right, the virtual ball goes where the real ball went. At first "they're not even close" [SMH-GOLF 6:56]. The simulator gives garbage until configured right [SMH-GOLF 6:20, 6:35].
- About nine friction and bounce parameters mattered [SMH-GOLF 7:07, 7:23]. Grid search was impossible (100 values each would be on the order of a quintillion combinations) so he used a stochastic solver [SMH-GOLF 7:42, 8:05].
- The objective was gamed: summed distance from the real path was minimised by a ball that barely moved, so the solver cranked friction up [SMH-GOLF 8:29, 8:56]. Lesson: an error metric must punish the trivial solution (check against "do nothing").
- After about two weeks fighting the solver, he wrote a small interactive tool (keys change parameters, each change reruns and plots the 2D path) and hand-tuned good values in about an hour using his physical understanding [SMH-GOLF 9:17, 9:43, 10:04]. Disagreement worth noting: this is a case where a human-in-the-loop with fast visual feedback beat automated optimisation; it is one maker's experience, not a general rule.

## 7. Plan offline when online is too slow

- The aim had to be chosen in a few milliseconds of swing, too short to search in simulation, so the system precomputes every scoring hit over speeds and angles when the ball is placed, then at swing time matches the real swing to the most similar precomputed one [SMH-GOLF 10:23, 10:43, 12:03]. Precompute first took 15 to 20 hours, optimised to about an hour, then 2 to 4 minutes on a many-core machine [SMH-GOLF 11:21, 11:42].

## 8. Integration, failure analysis and fixes

- Expect integration to fail even when every part was tested: "When you put everything together, it never works." [SMH-HARD 15:33]. The program wheel jammed under load and needed many small design changes [SMH-HARD 15:34].
- Failures came in a bracket that converged: the hammer acted as a hole punch (fixed by tip shape and springs); a dull blade left no mark; a sharp one tore chunks; an in-between one worked [SMH-HARD 15:43, 15:54].
- Fixes interact: the far stronger grippers made the shell ejectors fail, though ejectors had worked when tested alone [SMH-HARD 16:21]. Retest earlier subsystems after changing a neighbour.
- Check directions and signs explicitly: the crank turned the way that jammed the hammer, despite a checklist item to verify rotation directions that had been ticked off; an extra idler gear reversed everything [SMH-HARD 10:49, 11:07, 11:20]. A shaft's rotation direction also had to be chosen so its torque did not pivot the grippers [SMH-HARD 7:52].
- Shared parts cost later: a pivot that doubled as the drive shaft was flagged as a double-duty part that might cause trouble later [SMH-HARD 7:52].
- A failure seen once and he hoped to tune away came back: when one shell ejected first, the air pressure escaped and the other shell stayed; a manual valve was the stopgap because a proper fix (pistons with check valves) could not be made reliable in a day [SMH-HARD 20:00, 20:29, 20:56].
- Mechanical feedback paths and sensors age badly: linear actuators made from threaded rod jammed or came undone and motors smoked [JB-WALK 7:43]. Communication lag from chained slow serial buses and 8-bit precision may explain an inaccurate kinematic model; the planned fix is a faster 32-bit controller [JB-WALK 21:46, 22:03].
- Repeatable errors are a clue to a systematic cause, not noise: the club was missing very repeatably, which led to the frame-offset discovery [SMH-GOLF 14:01, 14:24].

## 9. Iterate, then know when to change the approach

- Change the mechanism, not the tuning, when the limit is structural: trying many rubbers from soft to stiff did not help because the grippers could stretch in the twisting direction; the fix was tethers in the hub that are stiff in torsion but flexible radially, which held the egg about 100 times better [SMH-HARD 4:57, 5:20, 5:51].
- Change the architecture when its assumption is wrong: driving everything from one crank meant the program kept scribing and hammering after the egg had cracked; making each step independently controllable meant changing about 90% of the parts [SMH-HARD 17:43, 18:30, 18:56].
- Call a prototype done when it proves the concept, and list what the next iteration would fix rather than doing it now [SMH-HARD 20:51, 21:11, 22:20].
- Test with the real user: after all that work his wife rated the cracker 3 out of 10 (too big, complicated, ugly; she might use it if it only took a crank) [SMH-HARD 23:24, 23:53, 24:15]. The golf club scored 9 [SMH-GOLF 21:06].
- Abandon dead ends and keep what worked: Bruton dropped designs that were too heavy, too flexible (balsa), or never powered up, and returned to an earlier leg shape in a smaller servo-driven robot [JB-WALK 13:52, 14:56, 15:37]. He calls dropping the parallelogram leg in a later robot "a really bad idea" in hindsight, which is a warning against discarding a proven element while changing others [JB-WALK 18:27].
- Scale up only what is proven at small scale, and recheck: the small servo walker with per-joint RC gyros walked repeatably, but the scaled-up version did not, partly because the gyros' limited sensitivity adjustment no longer matched the bigger robot's dynamics [JB-WALK 17:20, 18:49, 19:03]. The first robot that balanced well used one IMU with PID controllers rather than per-joint gyros [JB-WALK 19:31].
- Cheap parts limit how far you can iterate; better actuators (around 100 pounds each for robot X, later ODrive drivers and brushless motors for openDog) came when funding allowed [JB-WALK 20:28, 22:23]. Bruton says he mostly gets things right first time now because accumulated experience tells him which mechanisms will work [JB-WALK 23:23].

## Weak or garbled sources

- JB-WALK is a retrospective, not a build log: it gives design choices and outcomes, rarely measurements or diagnostic method. Many component names are garbled (motor, chip and part names; "pickaxe" is PICAXE). Dates are approximate by his own account.
- SKY-SIM is mostly an installation and tutorial walk-through of Isaac Sim; the build-and-iterate content is in the URDF, gain-tuning and sim-to-real sections. Temperature units are not stated.
- SMH-HARD and SMH-GOLF are clear; both contain sponsor segments (ignored).

## Videos

| Code | Maker | Title | URL |
|---|---|---|---|
| SMH-HARD | Stuff Made Here | Why is this task so difficult for machines? | https://youtu.be/vJ43DjwLPGA |
| SMH-GOLF | Stuff Made Here | Robot golf vs holes that keep getting harder | https://youtu.be/2OfjZ3ORJfc |
| JB-WALK | James Bruton | My Walking Robotic History | https://youtu.be/JWvH5PHKK74 |
| SKY-SIM | Skyentific | Simulation took Control of my Robot Arm (NVIDIA Isaac Sim) | https://youtu.be/Eb2zuQxOBlY |
