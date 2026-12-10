# Italian sources: humanoid balance while reaching and manipulating

Both Italian videos feature the same person, Daniele Pucci, who led humanoid locomotion work at the Istituto Italiano di Tecnologia (IIT, Genoa) and founded Generative Bionics in 2025. IT-TEDX is his TEDx talk on locomotion. It is an engineer's talk for a general audience: about half is personal story and evolutionary biology, and the technical part is brief and has no equations. IT-INTV is a long interview with a tech YouTuber (Iacopo). It is mostly about the company: funding, strategy, Europe against China and the US, the GENE.01 robot, the Fincantieri welding project and ethics. It says almost nothing about balance. Both were transcribed with Whisper `medium` and translated into English by Claude (`out/transcripts/IT-TEDX.txt` and `IT-INTV.txt`, not in git). The translation is high-confidence. The speech is clear and Whisper's Italian is good; errors were mostly names and English loanwords, fixed in brackets: "Dark Power Board Challenge" → DARPA Robotics Challenge, "fisica leai" / "Lea" → physical AI, "Figur" → Figure, "Unitrix" → Unitree, "l'Isatsu" → Lisa Su, "headcare" → healthcare. A few remain uncertain and are marked: "all'estero di tecnologia" (probably the IIT), "modo repulsivo" (probably the propulsive phase of the leg), "l'algume" (an object the Unitree hand touched while cooking), and "V doppia" (a welding-robot model name, possibly W). The interview's line breaks fall mid-sentence, so its timestamps are approximate to a few seconds. Because neither source is a technical lecture, the rubric below is thin, and that thinness is itself a finding.

## Centre of mass

- Pucci reduces the robot to a pendulum. A first answer to where to put the foot is the point where that pendulum would come to rest exactly upright, and this observation is enough to build walking controllers that move the robot through space [IT-TEDX 8:32, 8:39, 8:49]. This is the capture-point idea in plain words; he does not name capture point, LIPM or ZMP.
- Walking is "falling": he splits it into three parts, with balance as the fundamental one, then the swing of the leg that seeks contact, then the propulsive push of the leg that matters in running [IT-TEDX 5:54, 6:01, 6:17, 6:20].
- Going from four legs to two freed the hands but made humans unstable; balance is the price of manipulation [IT-TEDX 6:07, 6:12].
- How the centre of mass is estimated, or centroidal momentum: not covered.

## Foot contact

- Humans move by managing the contacts between body and environment, and humanoid robots are still far from this [IT-TEDX 5:07, 5:12, 5:25].
- Staying upright means controlling interactions with the environment. Internal forces (the robot's equivalent of muscle contraction) generate accelerations, so a controller that keeps the robot standing must control the forces between robot and ground [IT-TEDX 7:06, 7:09, 7:21, 7:29, 7:33]. This is a force-control, contact-centred view of balance rather than a position or ZMP view.
- iCub (just over 1 m, about 30 kg) has force sensors that measure how hard it is being pushed, and a tactile skin that tells it where [IT-TEDX 6:36, 6:40, 6:51, 6:59, 7:01].
- Feet are one of the two parts customised per application on GENE.01, along with the hands and the outer shell [IT-INTV 25:47, 25:49].
- Support polygon, stepping strategy in detail: not covered.

## Arm and upper-body motion

- Manipulation and energy efficiency are named as the two drivers that produced upright bipedal walking [IT-TEDX 3:14, 3:24]. That is the closest either source comes to linking reaching and balance, and it is evolutionary, not a control method.
- At IIT around 2023 the team captured human movement with sensor suits, recording not only postures but also interaction forces, which he calls harder, trained AI models on it and put them on the robot [IT-INTV 9:29, 9:35, 9:37, 16:10, 16:30]. A five-fingered, human-shaped body makes it easier to transfer such models, because the data has the human's morphology [IT-INTV 9:43, 9:51, 10:07].
- Physics should be used as a regulariser on machine-learning models to reduce how much data is needed [IT-INTV 12:04, 12:12].
- Co-design: a hard question is whether to put a heavy or a light motor in the knee, because where mass sits in the body changes the whole robot's performance; he wants AI to generate the mechanical design for a task [IT-INTV 7:11, 7:15, 7:27, 7:43].
- Whole-body optimisation versus learned policy: not covered explicitly. The TEDx talk describes model-based force control; the interview describes learned models from human data. Neither says how a reach is coordinated with the legs, and carrying a load while reaching is not covered.

## Disturbances

- Compliance is the key property of his controllers: when someone interacts with the robot it must not fall, and it must not hurt the person [IT-TEDX 7:51, 7:54, 8:02, 8:05].
- Pushes are sensed by the force sensors (how hard) and the skin (where) [IT-TEDX 6:54, 7:01]. GENE.01 adds a skin meant to sense proximity [IT-INTV 13:52, 13:57].
- Low-ratio gearing made actuators "transparent" (you push the robot and it yields), and Pucci credits that hardware change, around 2023, for making reinforcement learning from simulation transfer almost directly to small, agile robots [IT-INTV 22:43, 22:48, 22:59, 23:04, 23:13, 23:17].
- Slips, uneven ground and loads: not covered.

## Recovery

- Not covered. Neither video discusses recovery steps, falling safely or standing up.

## Engineering failures and how they were resolved

- **Walking is unsolved.** The DARPA Robotics Challenge showed walking is still an open problem [IT-TEDX 5:28, 5:32]. His response is to understand walking first (balance, swing, push) before writing controllers, and to start from a pendulum model [IT-TEDX 5:38, 8:32]. No specific failure of his own is described.
- **Hardware stopped RL reaching the real robot.** Before low-ratio, transparent actuators, policies trained in simulation did not transfer; after them they could go to the robot almost directly [IT-INTV 22:52, 23:04, 23:13]. Cause and fix are both stated, but only at this level of detail.
- **Off-the-shelf robots overheat and lock up.** The interviewer's team tried teleoperating a Unitree to cook carbonara: the shoulder overheated within 15 minutes and the hand locked as soon as it touched an object [IT-INTV 24:03, 24:07, 24:11]. Pucci's answer is a robot built for measurable value on one problem, not entertainment [IT-INTV 24:17, 24:23]. This is the interviewer's anecdote, not Pucci's engineering.
- **Learned behaviour was unpredictable.** The first robot driven by models trained on human data moved in ways the team could not predict, for example following an investor and hugging him [IT-INTV 16:32, 16:35, 16:39]. Their fix is a human always connected for supervision, careful selection of training data, and guardrails that restrict what the robot may do [IT-INTV 29:05, 29:12, 29:24, 29:39, 29:48].
- **The simulator is not the site.** For the Fincantieri welding robot, the yard is rebuilt in simulation first, and he expects the robot will not perform as imagined, so iterations and customisation follow [IT-INTV 27:40, 27:45, 27:52, 27:54].

## What this community emphasises

Weak, because it is one researcher in two non-technical videos. What stands out is a contact- and force-centred view of balance: stand by controlling forces against the world, and make the robot compliant so that touch neither topples it nor hurts a person. Whole-body skin and force sensing are presented as central, not optional. Both videos also lean on biology: why humans walk, energy efficiency, and human biomechanics as an input to generating the robot's design ("Generative Bionics"). The interview adds a European framing: industrial certification (a weld must meet a quality claim), supply-chain security, open-source platforms and human supervision, against Chinese robots he places in "entertainment". The one quote: "Perhaps we do not realise it, but we walk by falling" [IT-TEDX 5:54].

## Videos

| Code | Speaker or channel | Title | URL | Length | Source type |
|---|---|---|---|---|---|
| IT-TEDX | Daniele Pucci, IIT | Locomozione: dagli umani ai robot umanoidi (Locomotion: from humans to humanoid robots), TEDx | https://youtu.be/Dj0TuMMW9Fo | about 9:45 | Engineer's talk (general audience) |
| IT-INTV | Daniele Pucci, Generative Bionics, interviewed by Iacopo | L'italiano che sta costruendo un esercito di robot (The Italian who is building an army of robots) | https://youtu.be/AFn4Gc0ZSN8 | about 30:35 | Interview (mostly company and strategy; partly promotional) |
