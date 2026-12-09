# Toolpath, version 1: where the brush tip goes, and when

A toolpath is robot-independent motion: the brush tip's path through time for one studio layout. A planner writes it from a PAL document and a studio; a robot adapter, simulated or real, follows it. The schemas are [`toolpath-1.schema.json`](toolpath-1.schema.json) and, for the studio, [`../studio/studio-1.schema.json`](../studio/studio-1.schema.json).

## Frames

All lengths are mm and all times seconds.

| Frame | Origin and axes | z |
|---|---|---|
| `workspace` | The studio's world frame: on the floor in front of the easel, z up. Its layout is the studio file's to define. | Up. |
| `canvas` | PAL's canvas frame: top-left of the painted surface, x right, y down the canvas. | Height above the surface, along its `normal` (toward the painter); 0 is touching. |
| `palette` | The palette's top-left, x and y along its edges. | Height above the palette, along its `normal`; 0 is in the paint. |

The **studio** file gives each surface's pose in the workspace frame: `origin`, `x_axis` and `y_axis` (unit vectors along the frame's x and y), and `normal` (the unit vector away from the surface, toward the painter). The normal is given explicitly rather than computed, because a canvas frame with y pointing down has the opposite handedness from the workspace frame. A point (x, y, z) in a surface frame is at `origin + x * x_axis + y * y_axis + z * normal` in the workspace. Since studio 1.1 it may also say where the robot stands (`robot`: its `base` in mm and the direction it `facing`s, in degrees about z): a layout from a real room (`environment/capture/studio.py`) puts the robot where it stands in that room.

## Segments

The toolpath is a list of segments, in order. Each is a list of waypoints `[t, x, y, z]` in one frame:

| `kind` | `frame` | Carries | Meaning |
|---|---|---|---|
| `travel` | `workspace` | | The brush moves between surfaces or strokes, lifted. |
| `dip` | `palette` | `paint`, `brush` | The brush goes down into a paint's well and up: it now carries that paint. |
| `paint` | `canvas` | `stroke`, `paint`, `brush` | The brush paints one PAL stroke (or part of one): z = 0 while it touches. |

Every PAL stroke ID appears on at least one `paint` segment, in PAL's order, so an execution result can be traced back to the stroke that caused it. `wells` gives each paint's place on the palette.

How a planner turns PAL into segments (how a fill is covered, how high and fast the brush moves) is the planner's choice, documented with the planner. A robot adapter must not depend on those choices, only on the segments.

## Versions

A new optional field is a minor version; anything that changes how a toolpath is read is a new major version with a new schema file.
