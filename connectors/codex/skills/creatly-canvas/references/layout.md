# 2D Compact Layout

When creating a batch of nodes/groups or tidying layout, use both horizontal and vertical space so the resulting bounding box has a balanced aspect ratio (`W / H` close to 1) instead of a single long row or column. Always honor explicit user-specified positions, timelines, or ordering first.

## Rules

1. **Measure real display bounds.** Compute bounding box width `W` and height `H` from node display dimensions (not raw 2K/4K image pixel sizes). Read only position/dimension/container fields needed for layout.
2. **Inside-out ordering.** Lay out child nodes inside each group first, compute the group's `dimensions` with header padding, then arrange top-level groups and standalone nodes as blocks. (When creating new groups, create the parent group first to get its ID, then place children with relative coordinates.)
3. **Choose columns by node aspect ratio.** Start with `cols ≈ round(sqrt(N * avgHeight / avgWidth))` clamped to `[1, N]`, test neighboring column counts with spacing, and pick the layout with `W / H` closest to 1 and minimal gaps.
4. **Maintain clean spacing.** Align edges, leave room for titles/ports/group headers, and advance each row by the tallest item in that row.
5. **Expand the shorter side on additions.** When adding to an existing canvas, fill available open space or extend the shorter overall axis (add horizontally to a tall canvas; add vertically to a wide canvas). Only move new or explicitly requested nodes.

## Coordinates & Safety

- Child `position` is relative to `parentNode`; groups are positioned relative to their parent container. Convert carefully when computing global bounds and writing back relative coordinates.
- Layout updates modify only `position` and group `dimensions`—preserve IDs, labels, prompts, media, references, `parentIds`, and aspect ratios.
- Check returned coordinates when available. If the server omits bounds, report that overlap and containment are unverified.
