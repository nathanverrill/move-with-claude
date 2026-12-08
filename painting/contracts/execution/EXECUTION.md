# Execution result, version 1: what a robot actually did

A robot adapter, simulated or real, follows a toolpath and writes what happened. This lets Claude, or anyone, tell an **artistic** problem (the PAL was wrong) from an **execution** problem (the robot did not do what was planned). The schema is [`execution-1.schema.json`](execution-1.schema.json).

| Part | Meaning |
|---|---|
| `source` | The toolpath (and PAL) it executed. |
| `robot` | What executed it: `name` (e.g. the robot model, its source and controller) and `simulated`. |
| `strokes` | One entry per toolpath paint segment, in order, by PAL stroke ID. `touched`: first and last time the brush touched the canvas (null if never). `contact_fraction`: the share of the planned contact time it actually touched for. `error_mm`: mean and max distance between the achieved and the planned brush tip while it should have touched. `path` (optional): the achieved tip positions while touching, `[t, x, y, z]` in the canvas frame. |
| `dips` | Each dip: the paint, when, and whether the brush reached the paint. |
| `failures` | Anything that went wrong, timestamped and, where it applies, with the stroke: `unreachable` (no joint angles put the tip there), `tracking` (error over the adapter's limit), `no_contact` (a stroke the brush never touched), `missed_dip`. |
| `summary` | The adapter's totals: strokes, contact, errors, time. |

What counts as touching (for example, within 1 mm of the surface) and the error limit are the adapter's choices, documented with the adapter.

Units: mm and seconds, in the toolpath's frames. Versions as for the other contracts: a new optional field is a minor version, anything else a new schema file.
