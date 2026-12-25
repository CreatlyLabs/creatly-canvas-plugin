# Modern Japanese TV Anime Look Specification

Use this specification when the user requests **authentic modern Japanese TV anime** character designs, close-ups, scenes, or anime video segments—avoiding generic digital illustration, painterly thickness, or retro cel-noise drift.

## 1. Core Visual Pillars (Priority Order)

1. **Designed Eyes:** Large, structured eyes with a thick tapered black upper lash line; two-tone iris (darker upper half, bright luminous crescent on the lower half); one small hard white catchlight placed consistently on the same side of both eyes; a clean grey cast shadow along the top of the sclera.
2. **Blade-Like Hair Clumps:** Hair grouped into sharp, pointed strands (not uniform blobs or stray realism), light-to-dark root-to-tip gradient, thin vertical specular highlights, and a crisp bright rim edge. Brows and eyes remain subtly visible through bangs.
3. **Simplified Geometric Face:** Straight cheeks tapering to a pointed chin, minimal triangular nose shadow with a tiny highlight dot, and a short broken/clean line for the mouth. Omit realistic nostrils, detailed lips, nasolabial folds, and eye bags.
4. **Flat Cel Shadows by Default:** Clean, sharp-edged flat shadow shapes under the chin and bangs. Hand-drawn hatching (`touch lines`) is an *emotional accent only*—never put hatching on neutral character sheets or everyday wide/medium shots.
5. **Tapered Variable Line Weight:** Fine, clean ink outlines that taper at ends; reserve the heaviest black strictly for upper eyelashes (never uniform thick outlines around the whole body).
6. **Clean Digital Color & Lighting:** Bright warm-beige skin with a very subtle gradient, a near-white rim light on one side, and clean digital backgrounds (softly defocused in close-ups, layered foreground/midground/background in wides). Avoid *90s hand-drawn, cel grain, film grain, thick ink outline, watercolor, paper texture*.

## 2. Modular Image Prompt Blocks

Assemble blocks concisely (~250–300 words): **Style Block** + **Face / Profile / Full-Body Block** + character/action/scene + **Negative**.

- **Style Block:**
  > Modern Japanese TV anime broadcast screenshot, finished production cel-shaded animation. Fine clean ink lines with variable tapered weight; heaviest black strictly on the upper lash line. Bright warm-beige skin with subtle soft gradient and a crisp near-white rim light on one side. Clean digital image with no paper texture or film grain.
- **Face Block (close-up / medium):**
  > Straight cheeks tapering to a pointed chin, minimal triangular nose shadow with a small highlight, short clean mouth line. Large designed eyes with thick black upper lash line, two-tone iris dark on top with a bright luminous `<color>` lower crescent, one small crisp white catchlight, subtle grey shadow along the top of the sclera. Hair in sharp blade-like clumps with light-to-dark gradient, thin vertical highlights, and outer rim light; brows and eyes visible through bangs. Clean flat light-brown cast shadow under the chin, no hatching.
- **Profile Block (side view):**
  > True side profile drawn with a single fine contour line: forehead tucked behind bangs, sharp upturned nose tip, minimal lip contour, pointed chin. Narrow vertical triangular eye with compressed iris along the front edge; clean flat warm-grey neck shadow, no hatching.
- **Full-Body Block (distant / full figure):**
  > 7.5-head proportions, broad shoulders, slim waist, long legs. Small clean face with readable iris color. Broad simplified clothing folds with two-tone shading plus one crisp rim highlight; no micro-stitching or clutter.
- **Portrait Background Block (character sheets / close-ups only):**
  > Clean digital painted anime background, softly defocused behind the figure with two or three broad architectural shapes and soft light bokeh; crisp ink lines on character, no black outlines on background.
- **Negative Tail:**
  > No dark under-eye circles, no stubble, no realistic nostrils or detailed lips, no uniform thick black outline, no watercolor, no paper grain, no text, no watermark.

## 3. Three Dramatic Intensity Tiers

Vary rendering by emotional beat rather than keeping every shot identical:

| Tier | When to Use | Visual Treatment |
| --- | --- | --- |
| `CALM` | Dialogue, walking, establishing | High-key clean lighting, normal eye proportion, flat cel shadows, **zero hatching**, soft background |
| `TENSE` | Discovery, held breath, confrontation | Slightly wider eyes, slightly contracted iris, single crisp sweat drop, heavier bang shadow, optional single hatching patch (under chin or bang shadow), subtle Dutch tilt |
| `PEAK` | Climax, decisive strike, awakening | Extreme close-up, whole face tinted a single cool hue (skin & sclera shift while iris & rim stay bright), glowing iris, pinpoint pupil, hatching across eye sockets and nose bridge, hard white rim light, strong Dutch tilt |

Use `PEAK` sparingly (1–2 times per sequence) so contrast lands.

## 4. Video Style Block (Anime Video Models)

When writing anime video prompts, embed these `LOOK` and `ONE HAND` rules inside `[STYLE LOCK]` and tag each shot `CALM`, `TENSE`, or `PEAK`:

```text
LOOK: Modern Japanese TV anime, finished broadcast animation from first frame to last. Thin clean ink lines with tapered ends; heaviest black strictly on upper lash lines. Large designed eyes with thick black upper lash, two-tone iris (dark upper, bright <color> lower crescent), one small hard white catchlight, grey upper-sclera shadow. Hair in sharp blade-like clumps with light-to-dark gradient, thin vertical highlights, and outer rim edge; brows and eyes show through bangs. Simplified geometric faces: straight cheeks, pointed chin, small triangular nose shadow, short mouth line. Flat cel shadow shapes; hatching appears only in shots marked PEAK or explicitly requested. Bright warm skin with soft gradient and near-white rim light. Clean painted digital backgrounds without ink outlines. No paper texture, no film grain, no thick uniform outline, no watercolor, no 3D CGI.
ONE HAND: Every shot is drawn by the same animation unit with consistent face design. INTENSITY shifts only where tagged: CALM is bright and clean; TENSE adds wider eyes, smaller irises, one sweat drop, slight tilt; PEAK tints the face one cool color with glowing irises, pinpoint pupils, eye-socket hatching, and one hard white rim light.
```

## 5. Quick Fixes

| Drift | Fix |
| --- | --- |
| Looks like polished illustration / painterly | Remove *hand-drawn, watercolor, detailed lighting*; add *TV anime broadcast screenshot, simple two-tone cel shading, large clean color planes* |
| Uniform thick outlines / too old or heavy | Specify *fine tapered ink lines, heaviest black only on upper lash*; enlarge eyes, shrink nose/mouth |
| Flat solid-black hair | Shift to dark blue-grey with *sharp blade-like clumps, light-to-dark gradient, vertical highlights, bright outer rim* |
| Unwanted hatching on character sheet | Explicitly state *clean flat cel shadow blocks with zero hatching lines* |
| Style reference copying someone else's face | State *match line weight, eye construction, hair clumping, and cel shading from [Image 1] only—do not copy its character or outfit* |
