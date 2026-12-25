# Asset Image Prompting Specification

Asset images serve as locked references (`[Image N]`) for downstream video generation. Each asset should lock **one clear responsibility**—define what it locks and what it ignores before writing the prompt.

## 1. Asset Types

| Asset | Locks | Ignores | Aspect | Notes |
| --- | --- | --- | --- | --- |
| Character bust portrait | Face, hair, upper outfit, surface finish | Pose, background, lighting | 3:4 | Neutral solid backdrop, soft light; specify concrete facial details |
| Character full-body | Full outfit, footwear, proportions | Face (defer to finalized bust) | 3:4 | Front standing pose (or side-by-side full-body + head-and-shoulders) |
| Empty scene (wide) | Room layout, props, light sources & direction, palette | Camera angle | 21:9 (or project ratio) | State camera wall/facing and exact door/window counts |
| Reverse-angle scene | Opposite wall of the same room | — | 21:9 | Must match the shared spatial map |
| Shot-specific local frame | Exact framing/lighting for a tricky shot | — | 21:9 | Compose directly at the shot's camera position |
| Single-attribute ref | One trait (sleeve color, shoe, prop detail) | Quantity, framing, backdrop | Any | Tight crop; state "reference X only" |
| Color card | Palette, value distribution, saturation | Composition, subject | Any | Sampled from approved frames |
| Style exploration | Visual style comparison | — | 21:9 | Text-only (no image references) |

## 2. Prompt Structure & Discipline

- **Order:** Style statement → shot size, camera position & focal length → subject & facing → expression & gaze → outfit → foreground / midground / background → props → light sources, direction, color temp & contrast → focus → negative constraints.
- **Keep concise (~250–300 words max):** Write only camera-visible facts for a single instant. Avoid metaphors, internal tags, local paths, or parenthetical commentary.
- **Pre-action (`t=0`) frames:** When generating a key visual to feed into video, depict the *ready* state ("hand just touching the brass handle", "about to exhale"), not the completed action.
- **Style statement first:** Be concrete about proportions, surface materials, and rendering finish. For stylized characters, explicitly describe hands and feet so close-ups do not drift into photorealistic hands.
- **Avoid stop-motion trigger words** (*puppet, doll, figurine, stop-motion*) on assets that will feed smooth video generation unless the user explicitly wants stop-motion style.
- **Per-reference role:** Declare what every `[Image N]` supplies and what to ignore (e.g. `[Image 1] locks character likeness only—ignore studio backdrop and collage layout`).

## 3. Spatial Map First

Before generating multi-angle scenes for a location, establish a concise **Spatial Map** (stored on the scene overview storyboard card):
- What sits on the North, South, East, and West walls.
- Exact counts of doors, windows, arches, and pillars.
- Furniture placement, facing, and practical light sources.
- Convert compass facing to screen left/right for every camera angle (e.g., facing East -> North is screen left, South is screen right).
- Keep light direction consistent across all angles of the same scene. If a visible window causes unwanted bright backlight, adjust the camera angle so the window stays off-frame.

## 4. Preventing Reference Copying

Image models readily copy reference framing, camera angle, and object counts:
- **Keep the scene reference attached** when generating new angles or shot frames of the same location so materials and furniture stay consistent, while explicitly writing *"match room, furniture, and materials from [Image N], do NOT copy its camera angle"* and locking the new framing in text.
- **When fixing a wrong camera angle or layout:** Drop the failed previous version from references (otherwise the model clones the wrong angle); keep only the valid scene + character references and specify the new symmetry/edges explicitly.
- **Style/texture references:** Explicitly state *"reference surface texture, atmosphere, and lighting only—do not copy architecture or composition."*
- **Style comparisons:** Generate text-only with zero image references so styles diverge cleanly.
- **Quantity/shape drift:** Remove any reference introducing extra objects and lock the exact count in text ("a single thin notebook, no text on cover").

## 5. In-Place Editing Without Drift

For targeted edits (removing a door, shifting a prop, adjusting lighting):
1. Attach the approved base image as `[Image 1]`.
2. State *"keep framing, camera angle, and furnishings identical to [Image 1]; change ONLY X"* with exact spatial specifics.
3. Always compare against the **original approved base** across multiple edit rounds—repeated sequential edits gradually erode background details (paintings, lamps, props). Re-anchor from the clean base image and name critical background elements to preserve.
4. If the room contains wall portraits, write *"no people in the room"* instead of *"no people"* so portraits are not erased into empty frames.
5. To make a scene darker with stronger contrast, simultaneously pull shadows toward near-black *and* strengthen practical light sources (brighter flame, larger candle pool) so highlights stay crisp rather than muddy. Keep night skies dimly textured (deep slate/blue mist) rather than flat pure black.
