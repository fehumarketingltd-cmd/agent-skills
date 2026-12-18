# Construction and fidelity

## Choose a durable representation

Continue in the native scene or generator when available. Preserve existing controls and intentional style. For a new build, keep metric source geometry, stable names, parent transforms and traceable dimensions. Separate levels, structure, finishes, fixed equipment, furniture, small items, outdoors, lights and cameras. Use a single definition for shared walls and parametric repeated objects. Link attached details to their supports so a correction moves everything together.

Model at true size in local coordinates near the origin. Store site orientation separately from geographic data. In Blender, use XY for plan metres and +Z for height. For an engine using glTF Y up, export (X, Z, -Y) once. Verify basis, unit scale and front faces after import.

## Optional metric shell helper

Use `scripts/build_shell.py` when a Blender start is useful. Write a private UTF-8 JSON specification from measured data. Build it outside the skill directory. Use a new output location. Resolve paths from the skill folder or supply absolute paths.

~~~text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/build_shell.py -- work/shell.json work/base
~~~

This generates `shell.blend` and `shell.glb` for an intermediate check. In a project generator, use a fresh scene, import the module and call `build(data)`. Alternatively reopen the editable file and add the remaining geometry, material, lighting and camera passes. In another tool, implement the same geometric constraints with its native API.

| JSON record | Required fields and conventions |
| --- | --- |
| Root | `unit` equals `"m"`, `levels` is a nonempty array |
| Level | `id`, absolute finished floor `z`, clear `height`, `walls` array, optional `slabs` array |
| Slab | `id`, `kind` floor or ceiling, `thickness`, `outline` as a simple counterclockwise array of [x,y] pairs with no closing duplicate. Optional local `z` is floor top or ceiling underside. Defaults are 0 and level height. Split slabs around stair voids. |
| Wall | `id`, `start` and `end` as directed centreline [x,y] pairs, `thickness`, optional `height` and `openings` array |
| Opening | `id`, `kind` passage, window or door, `offset` from directed start to nearer jamb, `width` along wall, `sill` above level, `height` from sill. Use rough cut sizes. |
| Window extras | `leaves` is a positive integer giving equal glazed sections. Optional `frame` is border width, `inset` is signed distance from centreline toward local +Y. |
| Door extras | `hinge` start or end denotes the nearer or farther jamb. `flush` left, right or middle places the closed leaf. Optional `leaf_depth` is thickness. Optional `casing` adds trim on the side opposite the flush face. |

Use short unique text IDs throughout. Leave room for generated names such as `id/pivot` under Blender's 63-byte object name limit. Local +X follows the wall. Local +Y is the left normal when walking from start to end. Project a measured jamb J onto the directed wall with offset = dot(J - start, unit direction). A finished-face margin can differ from this offset at a return. Supply resolved wall ends and seam positions.

The helper cuts real holes, creates simple slabs and fits basic leaves and glazing. Door pivots start closed. At a start hinge a positive rotation about local Z moves the free edge toward +Y. Reverse the sign for an end hinge. Add swing stops, hardware and the observed opening state yourself. Refine nonuniform divisions, complex joints, slopes, trim and surface finishes in the editable scene. The helper does not infer layouts or finish rooms.

## Refine in order of spatial impact

1. **Envelope.** Check outer footprint and room clear spans. Butt, mitre or join walls at corners without overlapping visible faces. Trace offsets and recess depths. Close exposed cores at returns and lintels. Fit each interior finish to its face, including reveals, with continuous normals where smooth. Check both sides in grazing light for grey strips, seams and light leaks.
2. **Vertical structure.** Align columns, joists, stairs and landings across levels. Match riser count and top step. Clip sloped walls to the roof underside and close junctions around beams, dormers and valleys. Verify eaves, edge offsets, adjacent roof fronts and ridge heights against elevations. Distinguish ridge lines, gutters, rainwater downpipes and thin conductors by connections and diameter.
3. **Openings.** For every door, record the room-facing flush side, visible casing, reveal, hinge edge, swing, handles on both sides, inserts and threshold. Check against views approaching and leaving. For each window, match actual leaf count, fixed panels, mullions, handles, sill and reveal depths, interior/exterior frame colours, glazing and radiator alignment. Match blind cassette height to its support, verify top gaps and bottom rail, slat spacing, fabric weave or metal finish.
4. **Surfaces.** Align tile size, joint width and origin to an uninterrupted run. Follow plank direction, grain, transitions and thresholds. Reproduce the actual corner radius, shadow gaps, recessed baseboards and light strips around steps and returns. Connect mitres accurately. Preserve crisp architectural corners where observed. Do not soften the building globally.
5. **Fixtures and services.** Anchor sinks to measured cabinet outlines. Check tap height and basin depth. Place rails, shower head, mixer, hose, screen swing and linear drain in the correct wall coordinate frame. Verify every switch, outlet group, vent, cable and control against the inventory, including blank wall where equipment is absent.
6. **Kitchens and built-ins.** Reconcile the full front elevation. Sum reveals, filler panels, cabinet widths, end panels and appliance bays. Centre integrated units within their own bay, align cutouts, distinguish a seam from a centreline. Match plinth recess, worktop overhang, hood depth, socket locations and splashback. Rebuild countertop clusters by distance from a fixed corner. Give a knife a tapered blade, spine and shaped grip, a kettle a profiled body, base, spout and open handle. Check attachment, scale and empty space between objects.
7. **Furniture and fabrics.** Fit footprint, seat depth, overall back height and negative space before detail. Use continuous profiles with controlled bevels, shaped padding, recessed seams, piping following the actual surface and contact deformation. Separate rigid supports from soft parts. Match blanket drape, clothing folds, hanger tension, footwear soles, trays, overlapping rugs and physical layer order. Check that straps and decorative edges do not float.
8. **Artwork and objects.** Use measured outer frame dimensions, gap sequence, grouped centre and elevation. When the source is authorized, rectify the four artwork corners, crop to the image, remove metadata, preserve aspect ratio and map it to the correct face. Exclude unrelated room pixels and incidental private data. For recreated designs compute actual intersections, clip internal strokes at boundaries, check handedness and avoid coplanar flicker. Model frame depth, edge finish and appropriate reflectivity.
9. **Vegetation and exterior.** Give branches volume, varied silhouettes and irregular density at the observed scale. Follow the actual base, textiles and decorations. Check grade, paths, boundaries, setbacks, clear driving direction and equipment placement. For a referenced manufactured item, prefer an authorized matching asset. Inspect its interior, groups and variants before adding missing parts. Correct scale and axes without distorting proportions. Preserve recognizable materials and visibility through glazing. Keep routes, moving parts, hinges, cable length and contact with the ground plausible in each state.

Apply only the relevant categories. These are inspection prompts, never a list of objects to invent.

## Materials, light and movement

- Match large shapes first, then silhouette, visible thickness, edge highlights, seams, surface variation and support shadows. Inspect close-up details from a normal standing viewpoint. Reuse shared meshes and materials with subtle evidenced variation. Use detail levels or instancing for dense repeated geometry.
- Use plausible surface roughness and texture scale. Treat colour maps as colour and roughness/normal maps as data. Avoid baked perspective, flash shadows, harsh bump on smooth paint, transparent sorting errors and stretched texture edges. Match wood grain across connected parts when present.
- Set exposure and white balance after restoring actual geometry and openings. Use daylight and fixture contributions with contact shadows. Give luminous strips a profile and soft local illumination. Check that other lighting presets still show the geometry correctly.
- Where a viewer is present, preserve navigation, floor visibility, collision boundaries, room labels, camera bookmarks and requested interactions. Animate changes along unobstructed paths with correct pivots and easing. Keep the scene inspectable at ground level as well as in plan view.
