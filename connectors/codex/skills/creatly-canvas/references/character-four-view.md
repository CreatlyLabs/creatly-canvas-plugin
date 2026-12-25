# Character 4-View Turnaround Template

Use this layout when the user requests a character 4-view sheet from an existing character reference: a single 16:9 white-backdrop studio sheet with a **front head-and-shoulders close-up on the left 1/3** and **three full-body A-pose views (0° front, 90° side, 180° back) on the right 2/3**.

If no character reference image is provided, inform the user before generating rather than inventing a locked actor.

## Prompt Template (Photorealistic / Live-Action)

Adapt medium/materials if the user specifies animation, 3D, or illustration:

> Create a single 16:9 horizontal photorealistic character turnaround sheet on a pure seamless white studio background, depicting the exact same person from the reference image across all four views.
>
> Left third: one strictly front-facing head-and-shoulders close-up looking directly into the camera, head level with no tilt or turn, natural neutral expression. Full head, hairline, chin, hairstyle, and head accessories in frame. Preserve exact facial proportions, bone structure, age, skin tone, brows, eyes, nose, lips, and natural asymmetries from the reference. Render natural skin texture, pores, age-appropriate fine lines, eyelashes, and stray hairs without airbrushing, beautifying, or artificial sharpening.
>
> Right two-thirds: three full-body photographs of the exact same person arranged left-to-right at 0° front, 90° true profile side, and 180° back view. Match the reference body proportions, shoulder width, and build. Consistent neutral A-pose with arms angled 20–30° downward and feet firmly planted. Keep identical scale, camera height, head-top and shoe-sole baselines across all three full-body views with clear spacing between figures. True 90° side and 180° back with no head turn or mirrored poses.
>
> Maintain identical outfit design, colors, tailoring, fabric layers, footwear, hairstyle, and accessories across all four views with realistic physical material response under soft neutral studio lighting. No props, scenery, extra people, borders, labels, or watermarks.

## Canvas & Verification Notes

- Create as a standard image node (`frame`) by default; only attach to a Subject Library asset plan if explicitly requested.
- Follow [Media Generation](generation.md) for model selection, `calculateCredits`, and budget approval.
- Remember that a 4-view sheet is one composite image (not four separate source files) and that any unseen back details are extrapolated from the reference.
