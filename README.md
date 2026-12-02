# Sobachatina

A StarfallEx procedural, Spot-inspired quadruped prototype for Garry's Mod.
**The Starfall processor is the visible moving body** (yellow Hunter cube),
not a hidden controller. Four mechanical legs use analytic two-link IK;
there is no stock dog model, bone animation, ragdoll, or separate body prop.

## Run

1. Install StarfallEx and ensure the Hunter cube models are available.
2. Copy `starfall/spot.txt` into your Starfall editor and upload it to a processor.
   Keep the `--@model` directive: it selects the actual chip body model.
3. Allow entity position/angle, freezing, appearance, parenting and hologram
   permissions if prompted. The server must allow at least 16 holograms.
4. Spawn on a broad, clear, flat floor with ample overhead clearance. Build takes
   at least 1.6 seconds (longer under server spawn limits). The body then raises
   itself to standing height. Keep people and props clear during initialization.
5. While alive and within 350 units, press **E** to toggle owner control.
   **W/S** walk forward/backward, **A/D** turn, **Shift** increases speed.
   Press E again to park; leaving the radius also stops movement. These keys
   still control your player: stand safely beside the robot and move with it.

## Implementation

- Server-authoritative body and 16 parented, non-solid holograms: upper link,
  lower link, knee block and foot pad per leg. Other clients see server entities;
  there is no custom networking protocol or required client script.
- Feet stay in world space during stance. Diagonal pairs take alternating,
  eased steps when stance error passes a threshold. Knees bend rearward using
  a projected bend pole; unreachable IK targets are clamped to avoid NaNs.
- Downward traces find walkable support. Unsupported terrain, large height
  changes, and body-hull obstacles stop requested movement. Body height follows
  mean foothold height; this version stays level rather than tilting on slopes.
- The chip is frozen and explicitly repositioned at up to 30 Hz. This is a
  **kinematic visual walker**, not a force-balanced robot: legs do not collide,
  carry weight, climb stairs reliably, or prevent all clipping. Initial raising
  is not hull-swept. Feet can slip at high speed or extreme reach.

## Tuning (`C` table)

Distances are Source units and durations are seconds.

| Setting | Default | Purpose |
| --- | ---: | --- |
| `upper`, `lower` | 43 / 43 | Link lengths; keep stance within their summed reach |
| `height` | 66 | Body origin above foot targets |
| `hipX`, `hipY` | 27 / 26 | Hip offsets from chip center |
| `stanceY` | 34 | Foot spread |
| `speed`, `sprint` | 65 / 100 | Travel speed; lower if feet lag or slide |
| `stepDistance` | 23 | Distance from neutral stance before stepping |
| `stepTime`, `stepLift` | 0.26 / 16 | Swing duration and clearance |
| `maxGroundChange` | 20 | Allowed support height change per check |
| `tick` | 1/30 | Update interval; raise to reduce CPU/network traffic |

Hologram `setSize` uses model bounds, so link dimensions do not assume a
particular Hunter cube unit size. The body model itself is **not scaled**;
if its installed model bounds differ, adjust hip spacing and standing height.
The cube core is intentionally an initial mechanical blockout, not a replica
of Spot's finished shell.

## Verification and limits

No live Garry's Mod/Starfall runtime is available in the development sandbox.
In-game behavior, permissions, custom processor model collision, multiplayer
replication/interpolation and quota cost remain unverified. Server-side visual
updates trade simplicity for bandwidth; test one robot before spawning many.

In-game checklist:

- Confirm the processor itself is the yellow body, all 16 parts appear, and
  re-uploading/removing the chip cleans up its holograms.
- Test E gating, W/S, A/D, sprint, parking, owner death and leaving the radius.
- Watch for diagonal stepping, rearward knees, ground contact and reach clamping.
- Try a wall, gentle slope and ledge; confirm blocked movement and inspect
  clipping. Do not treat this prototype as a safe moving physics platform.
- Have a second player observe movement; monitor Starfall CPU and network load.

Offline IK regression tests: `python3 -m unittest discover -s tests -v`.
These test the mathematical algorithm, not the Starfall runtime integration.
