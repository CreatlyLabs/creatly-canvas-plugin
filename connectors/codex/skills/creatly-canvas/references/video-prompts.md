# Video Prompting Specification (`[STYLE LOCK]` / `[SCENE / CONTINUITY]` / `[SHOTS]`)

Use this specification whenever writing or revising video prompts on Creatly (e.g. Seedance 2.5 or other multi-shot video models). Every prompt must be self-contained—never reference prior chat turns ("same as before", "continue previous clip"). Shots *within* the same prompt may reference each other ("continuing the lunge from S01").

## 1. Segmentation & Timing

- Respect the live model's duration window (e.g. Seedance 2.5: 4–30s).
- Split by location, time jump, or dramatic beat. When a segment exceeds ~8 shots, split into two ~10–15s clips sharing the same character, scene, and lighting references; describe the ending state of clip 1 as the starting state of clip 2.
- If one shot repeatedly fails, isolate and test-shoot that single shot with the same references before merging back.
- Sum of all shot durations must equal the node duration.

## 2. Standard 3-Section Structure

Use these exact section headers separated by a blank line. Do not add a `[SOUND]` section—embed dialogue and sound cues inside shots and set `bgm=true` (the master audio switch).

```text
[STYLE LOCK]

<Duration>s, <aspect ratio, e.g. 21:9 widescreen>, <rendering finish>, <one-line genre/premise>, <M> sequential shots with <M-1> explicit hard cuts. <Pacing & energy: what is already in motion on frame 1, physical weight>. No posed hero entrances, no slow-motion, no freeze-frame ending. Smooth continuous motion with natural optical motion blur.

Color & lighting references: [Image N] is the color card—lock palette and saturation only; [Image N] locks <specific light/atmosphere only>. Neither is a first frame; do not copy color grids or reference framing.

Shared fixed white balance and unified grading from first shot to last: <zone-by-zone HEX values for sky/exterior, shadows, midtones, key materials, light core; separate skin tone HEX applied to skin only>. Color temperature does not shift across cuts. Key light consistently from <screen direction, height, practical source>, creating <specific rim highlights>. Soft highlight roll-off, subtle fine texture. No subtitles, no watermarks, no UI.

[SCENE / CONTINUITY]

<Location: physical dimensions, materials, fixed architectural anchors—exact counts and positions of doors, windows, arches, railings, and where they do NOT exist>. Only <named characters> appear.

<Characters: age, facial structure, hairstyle, outfit colors; state which [Image N] locks likeness and which locks outfit; specify stylized hand/proportion rules and prop-hand rules>.

<Action & coverage logic: who initiates force, physical reaction, cloth/prop lag; medium/wide shots establish geography and footwork, close-ups emphasize contact or instant reaction>.

All left/right directions refer to screen left/right. <Camera side of the 180° axis>. <Starting positions; exact shot where characters cross and new screen sides>. Every action cut continues the motion already in progress—never replay the wind-up from a new angle. <Camera style>.

[SHOTS]

S01, 0.0–1.6s (1.6s). <Focal length mm> <physical camera position> <shot size>, <figure height ratio & visible body parts>. <Causal action chain with visible outcome>. <Single camera movement>. <Cut point mid-action>.

HARD CUT

S02, 1.6–2.1s (0.5s). ...
```

- **Multi-shot clips:** Place `HARD CUT` on its own line between shot blocks. For cuts on motion, specify the outgoing and incoming motion phases (`Cut on action`) so the model continues the movement instead of restarting it.
- **Single continuous takes:** Mark `NO CUT` and write internal timed beats without fake cuts. Achieve framing changes only through physical camera or subject motion.

## 3. Writing Strong Shot Blocks (`[SHOTS]`)

- **Timing:** Label each shot `S01, start–end (duration)` to 0.1s precision. Vary shot lengths naturally (action: 0.5–2.5s; dialogue/stealth: 2–4s; quiet POV: up to 6–7s; contact inserts: 0.5–0.8s).
- **Lens, physical camera & scale:** Name focal length (`24/28/32/35/40/50/65/75/85mm`), physical camera placement ("mounted above the lintel looking down", "behind his right shoulder at chest height"), shot size, and figure height ("fills two-thirds of frame height, head to shoes visible").
- **One camera move per shot:** Choose one—locked-off, tracking, push-in, pan, or gentle handheld drift ("minimal organic breathing drift, no jitter"). Mix locked frames and motivated moves.
- **Camera orbits:** Describe what is *revealed* rather than compass angles ("starts behind his head as a backlit silhouette, orbits past his right shoulder through profile to land on a 3/4 front view—always turning toward his face, never away").
- **Multi-beat reactions:** Break reactions into timed sub-beats with visible pauses ("0–1.2s chewing slows to a halt; 1.2–2.2s stares motionless, one blink; 2.2–3.5s recoils") and allocate ~4–5s for a 4-beat reaction.
- **Throw/catch & sudden reveals:** For high throws, lock the camera and let the object exit the top of frame for ~1s while the character tracks it off-screen before it tumbles back in; include the physical cause of the toss in the same shot. For sudden appearances, hold a quiet beat first, then snap into frame in ~0.4s with settling follow-through.
- **Spatial geography & eyelines:** When two characters are separated across close-ups, insert a 2s+ locked wide two-shot showing their relative positions. Lock screen-left / screen-right eyelines across every shot; if a character reference stares at the lens, explicitly write "do not lock gaze direction."
- **Lighting depth:** Avoid flat front lighting in night or firelight scenes—specify pools of practical light separated by near-black shadows (~70% frame in shadow) and attach a matching lighting reference frame.
- **Ending state:** Describe exact character position, facing, weight, hands, and prop placement on the final frame—with subtle breathing or flickering light so it never freezes like a poster.

## 4. Reference Assignment (`[Image N]` / `[Audio N]`)

Reference order defines `[Image 1]`, `[Image 2]`, `[Audio 1]`, etc. Re-number immediately if any reference is added, removed, or reordered.

- **Always use `REFERENCE` mode**—never mix `FIRST_FRAME` with `REFERENCE` in the same call. To anchor an opening frame, state `[Image 1] is the opening composition` in text.
- **Minimum size:** Every reference image must be at least **300 px on each side** (upscale smaller crops before uploading).
- **Mandatory anchors:** Attach every on-screen character's finalized portrait, the scene reference(s) for the location (never omit the scene reference or the model will invent a new room), and a color card.
- **Explicit roles:** State what each reference locks *and* ignores (e.g. `[Image 3] locks likeness only—ignore studio background and gaze`, `[Image 4] locks room materials and furniture only—do not copy camera angle`, `[Audio 1] locks vocal timbre only—do not copy spoken words`).

## 5. Dialogue & Voiceover

- Write dialogue inline inside the shot (`He speaks: "..."`) in the script's original language.
- Urgent lines start immediately on the cut; weighty or reflective lines begin after a timed beat (`pauses 0.8s, draws a quiet breath`).
- Cut to a 1.5–3s reaction shot (visible physical response: tightening fingers, swallow, shallow breath) when one speaker runs past ~6s or shifts attitude. Avoid three identical single close-ups in a row.
- **Voiceover:** State `<Speaker> is off-screen`, time each line, note that on-screen mouths do not sync to the voiceover, and describe dry close-mic vocal delivery.

## 6. Motion Smoothness & Forbidden Terms

- **Avoid stutter triggers in standard 3D/CG/live-action video prompts:** Do **not** write *puppet, doll, figurine, stop-motion, frame-by-frame, claymation*, and in video prompts avoid *clay, fingerprints, thumbprints* (let the reference image carry stylized matte surface texture while text requests smooth 3D CG motion).
- Add a smoothness clause in `[STYLE LOCK]` when needed: high-frame-rate continuous fluid motion on every frame, smooth arcs with natural ease-in/ease-out and optical motion blur, subtle breathing/blinking/finger motion even during stillness—no held frames or steppy cadence.
- **Exception (intentional stop-motion style):** Only when the user explicitly requests handmade stop-motion ("animated on twos"): remove all smoothness/high-FPS terms, generate **one shot per clip**, place the pacing specification *before* material texture (12 distinct poses per second, each pose held for 2 frames at 24fps, crisp pose-to-pose snaps with zero motion blur and stepped camera motion on tracks), and describe physical miniature materials.
