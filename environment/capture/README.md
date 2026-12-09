# Capture

Part of Move with Claude's [environment](../): **where** the robot works. Scan a room or an object with your iPhone and see it in [MuJoCo](https://mujoco.org), the physics simulator used for robotics and embodied AI, with the Franka Panda placed in it and its reach tested against the painting surface. The result is a plain MuJoCo model (MJCF) that any simulation can load; tasks such as [painting](../../painting/) use the room through contract files, not through this code.

Everything runs in Docker. The work is done by open-source tools; the scripts here only connect them:

| Step | Tool | Standard format |
|---|---|---|
| Read Apple's USDZ (RoomPlan, Object Capture, Reality Composer) | [usd2gltf](https://github.com/mikelyndon/usd2gltf) on [OpenUSD](https://openusd.org) | USDZ → glTF |
| Read a scan from any app | [trimesh](https://github.com/mikedh/trimesh) | GLB, glTF, OBJ, PLY, STL |
| Make the MuJoCo model | [obj2mjcf](https://github.com/kevinzakka/obj2mjcf) | OBJ + MTL + PNG → MJCF |
| Convex parts, for collisions | [CoACD](https://github.com/SarahWeiii/CoACD) (through obj2mjcf) | OBJ |
| View it | [MuJoCo Studio](https://github.com/google-deepmind/mujoco) (in `mujoco`) | in the browser |
| A robot in it | [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie)'s Franka Panda, with MuJoCo's `attach` | MJCF |
| Can it reach? | [mink](https://github.com/kevinzakka/mink) (inverse kinematics with collision avoidance) | |

`capture.py` adds only what no tool does. Phone scans are y-up and MuJoCo is z-up, so it turns the model upright, centres it and puts its floor on z = 0. It also shrinks textures to 2048 px, because MuJoCo keeps them uncompressed: an 8192 px scan texture alone is 200 MB for the browser to load.

## Capturing on the iPhone

Any app that exports a textured mesh in metres works. On an iPhone with LiDAR (Pro models):

- **Polycam**, **Scaniverse** or **3d Scanner App**: scan in LiDAR or room mode, export **GLB** (or OBJ). Textured, true scale.
- **RoomPlan** apps (Apple's room scanning): export **USDZ**. Walls, doors and furniture as simple shapes.
- **Object Capture** (Reality Composer): export **USDZ** for a single object.

Without LiDAR, photo-based capture in Polycam or Scaniverse also exports GLB, but the scale may be off.

Prefer a textured export: MuJoCo shows a texture but not per-vertex colours, so a PLY with only vertex colours loses them.

## Viewing a scan

AirDrop the file to the Mac, put it in `scans/`, then:

```sh
cd environment/capture
docker compose run --rm --service-ports capture scans/my-room.glb --view
```

Open http://localhost:8772. The first run builds the image. Without `--view` it only converts. The model is in `out/my-room/my-room/my-room.xml`, with its meshes and textures beside it.

Scans of your home are private and often large, so `scans/` and `out/` stay out of git.

To share the viewer, run [ngrok](https://ngrok.com) (installed and signed in) beside it: `ngrok http 8772` prints a public link. Anyone with the link sees your room and can take control of the simulation, though not of your computer. MuJoCo Studio also shows its logs and file paths. Stop ngrok to end the link.

Tests: `docker compose run --rm --entrypoint python capture -m unittest test_capture`

## A robot in the room

`scenes/whiteboard-panda.xml` puts a Franka Panda on the desk in front of the whiteboard in `scans/Whiteboard.glb`. It is plain MJCF: the room and the robot joined with `<attach>`, a box site `surface` on the board, and a `ready` pose. To place a robot in another scan, copy it and change the numbers. `find_surface.py` finds a whiteboard, canvas or sheet of paper (the largest bright, flat, upright patch) and prints its site:

```sh
docker compose run --rm --entrypoint python capture find_surface.py out/Whiteboard/Whiteboard.obj
docker compose run --rm --entrypoint python capture reach.py scenes/whiteboard-panda.xml
docker compose run --rm --service-ports capture out/reach/whiteboard-panda.xml --view
```

`reach.py` aims the tip of a brush, 10 cm past the fingertips, straight at a 7 × 7 grid on the surface. The brush is a point, not a shape. It reports each point as reached, blocked by the room (and what the arm would hit), or out of reach. It then holds each reached pose for 2 s under physics. In the viewer the points are green, orange and red, and each reached pose is a keyframe.

For the whiteboard, with the Panda 0.45 m out from it:

```
  R R R R R R R      38 reached, 8 blocked, 3 out of reach
  R R R R R R R      the bottom row: the hand would hit the desk top
  R R R R R R R      two above it: links 4 and 6 hit things on the desk
  R R R R R R R      out of reach: low and close to the arm's base
  R R R . R R R      held under physics: the brush tip strays 4 mm (at most 24 mm),
  R B B . . R R      and 1 of the 38 poses ends up touching the room
  B B B B B B R
```

## The hand-off to painting: a studio

`studio.py` writes the scene as a studio file, the contract painting works from: the canvas centred on the surface (facing the robot), the palette on the robot's table to its left, and where the robot stands, in millimetres in the room's frame. The whiteboard's is committed as `studios/whiteboard.studio.json`; it holds only those poses, nothing of the room itself.

```sh
docker compose run --rm --entrypoint python capture studio.py scenes/whiteboard-panda.xml --canvas 600x450 > studios/whiteboard.studio.json
```

Painting plans its brush motion for it, and its robot paints in the room (`--room`, the room's MuJoCo model, which stays out of git): see [painting](../../painting/README.md#painting-in-the-scanned-room).

## Known limits

- CoACD makes the scan solid, so its collision parts stand about 2 cm proud of the real surface. Contacts closer than that (a brush touching the board) need the real mesh, not the convex parts.
- Converting the whiteboard scan (146,000 triangles) takes about a minute, most of it CoACD.
- The browser loads the whole model before it shows anything: 83 MB for the whiteboard scene, about 30 s on this computer and longer over ngrok.
