# Environment

**Where** the robot works, in Move with Claude: a real place, as a MuJoCo model the robot can be simulated in. Tasks such as [painting](../painting/) happen in it.

| Folder | What it does |
|---|---|
| [`capture/`](capture/) | Turns an iPhone scan (Polycam, Scaniverse, RoomPlan and others) into a MuJoCo model of the room. It finds the painting surface (a whiteboard, canvas or sheet of paper) and tests the Franka Panda's reach to it. |

## What the environment gives a task

A task works from contract files, never from the environment's code. For painting, the hand-off is a **studio** file (`painting/contracts/studio/`): where the canvas, the palette and the robot are in the room, in millimetres with z up. `capture/find_surface.py` finds the surface, and `capture/studio.py` writes the room's scene out as a studio (`capture/studios/whiteboard.studio.json`), so painting plans for the scanned whiteboard and its robot paints in the scanned room. Painting also keeps a hand-written easel studio, for its baseline.

Both parts use the same robot and pinned tools: MuJoCo 4.1.0, mink 1.4.0, and the Franka Panda from MuJoCo Menagerie at commit `526cc49`.
