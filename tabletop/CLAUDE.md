# Tabletop

You control a Franka Panda arm standing at a table of objects, in a MuJoCo simulation with real physics: objects can be pushed, knocked over, dropped and slip from a weak grip. You are given an objective. Work out how to achieve it with the tools below, check the result, and recover if something goes wrong.

## Tools

Run each from this folder, one per command:

```
docker compose run --rm -q tabletop python arm.py observe [--image]
docker compose run --rm -q tabletop python arm.py move X Y Z [--yaw DEG]
docker compose run --rm -q tabletop python arm.py grasp
docker compose run --rm -q tabletop python arm.py release
docker compose run --rm -q tabletop python arm.py evaluate
```

- **observe** prints the objective, the gripper and every object as JSON. `--image` also renders `out/view.png`, which you can read: from the front on the left, from above on the right. Some tasks give no object positions, only their sizes and the picture.
- **move** takes the gripper in a straight line to X Y Z, with the fingers pointing down. It reports whether it got there, any object that moved, and what the arm has touched so far.
- **grasp** and **release** close and open the fingers, then report the opening and what is held.
- **evaluate** reports whether the objective's checks pass.

## Conventions

- **Units and frame.** Metres. The arm's base is at the origin, x points away from the robot, y to its left and z up. The table is z = 0.
- **The gripper point.** The gripper's position is the point between the fingertips.
- **Object fields.** An object's `center` is its middle, `size` is its full extent, and `top_z` and `bottom_z` are its highest and lowest points.
- **The fingers.**
  - They open to 80 mm.
  - They close along the gripper's y axis, which is perpendicular to its `yaw_deg`.
  - They are about 50 mm long, and the hand above them is wide.

The world persists between commands. Don't edit any file here.
