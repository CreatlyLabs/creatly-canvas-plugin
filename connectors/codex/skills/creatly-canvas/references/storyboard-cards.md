# Storyboard Script Cards

When planning a scene on Creatly, represent the storyboard with standard `text` nodes grouped per scene (note: legacy `scene` / `shot` node types are deprecated—use `text` nodes + grouping).

## 1. Scene Overview Card (`text` node)

Create one overview card per scene containing:
- **Segment scope & total duration** (e.g. `Scene 02 · 18s total, 6 shots`).
- **Spatial Map:** North/South/East/West walls, exact door/window/arch counts, furniture positions and orientations, and practical light sources.
- **Character positions:** Starting locations, hiding spots, and axis side.
- **Prop states:** Who holds what, in which hand.
- **Color & lighting key:** Dominant palette and light contrast.

## 2. Per-Shot Card Template (`text` node)

```text
S03 · <Short Shot Title>
Duration: 5.0s

Camera / Lens: <physical camera position, facing, height, focal length mm, movement>
Framing: <screen left vs. screen right elements, figure height ratio>
Action Beats:
0.0–2.0s | <visible action & physical consequence>
2.0–5.0s | <visible action & reaction>
Visual Goal: <the single new piece of story information in this shot>
Character Objective | Obstacle: <what they want vs. what blocks them>
Performance: <camera-visible cues—gaze, hands, breath, posture>
Lighting: <key light direction, shadow ratio, practical sources>
Sound: <diegetic sound; no music unless requested>
Dialogue: None / "<exact line>"
Continuity: <prop state, character position, exact ending pose>
Transition: HARD CUT
```

## 3. Shot Breakdown Guidelines

- **One core action per shot**, typically **2–8s** (with 0.5–1.0s contact inserts as needed).
- Start a new shot whenever shot size, subject, location, or key action changes.
- Rough shot count heuristic: `total seconds ÷ 5`, adjusted for dialogue turns and emotional beats.
- **Canvas group layout:** Arrange one scene/segment per group—top row for storyboard text cards, second row for reference/keyframe images, bottom row for video nodes (with the color card under the overview card), following [2D Compact Layout](layout.md).
