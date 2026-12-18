# Verification and handoff

## Decide what would prove the reconstruction wrong

Build checks from independent evidence before tuning the mesh. Use the user's tolerances if specified. Otherwise use uncertainty in observations for visual estimates and a small numeric tolerance for directly specified geometry. Keep these separate. Never loosen a test merely to match the current output.

- Check one overall span in each plan direction, floor-to-floor height, clear internal faces, room closure and all changed dimensions. Overlay horizontal sections at useful heights against the corresponding plans. Check position as well as size.
- For each significant item compare its width, two margins, height, depth and support plane. For repeated groups compare count, total occupied fraction and individual pitches. Use both outer trim and clear opening dimensions when applicable. Distinguish a missing object from a misplaced one.
- Trace a continuous route through each relevant threshold. Sweep a footprint appropriate to the requested navigation through the tightest points and corners, including the space behind furniture. Check handrails, projecting handles and low beams at their actual heights. Inspect door arcs, drawers, sliding panels and moving items throughout the motion. Record the narrowest gap and its location. For measured constraints, use the requested clearance rather than a universal assumption.
- Test height, offset normal to the support and lateral placement independently. Check intersections and floating items in actual 3D geometry. A horizontal extent alone cannot tell whether a cabinet touches its wall.

## Optional GLB checks

For static GLB 2.0 in standard Y-up metres, the Python 3.8+ helper traverses the default scene, applies nested node transforms and projects mesh positions onto a directed baseline. Supply world endpoints in right-handed plan coordinates [x,y,z] with z up. The glTF mapping is (x,z,-y). Convert other project bases first. Select exact unique node names or named ancestors. Use the exported names shown by `--list`.

~~~text
python scripts/check_glb.py work/model.glb --list
python scripts/check_glb.py work/model.glb work/checks.json
~~~

Example of an isolated synthetic check using an independently measured width and centre on a wall:

~~~json
{
  "checks": [
    {
      "id": "frame-placement",
      "source": "synthetic rectified view",
      "from": [0, 0, 0],
      "to": [5, 0, 0],
      "nodes": ["frame"],
      "width_m": 3.3333,
      "center_m": 2.5,
      "tolerance_m": 0.02,
      "fraction": [0.66, 0.68]
    }
  ]
}
~~~

- Each entry needs a unique `id`, `source`, `from`, `to` and `nodes`. With no targets, the check reports extents and tests containment. `width_m` and `center_m` require `tolerance_m`. The centre is a distance from the first endpoint along the baseline. `fraction` is an inclusive range. Allow intentional overhangs only with `allow_overhang` set to true.
- For a directed gap add `"gap_to": ["next-item"], "min_gap_m": 0.15` with a threshold supported by the task. This measures the second minimum minus the first maximum. Negative means projected overlap. Use appropriate subsets at the same cross-section. Projection alone cannot prove collision or access.
- Read `start_m` as the first margin and `margin_end_m` as the other. Reverse the baseline to reverse the observer direction. Use vertical baselines for height and a wall-normal baseline for depth. Include relevant trim and protrusions in a clearance check. Exclude unrelated descendants when checking a single part.
- Exit 0 means the supplied checks passed, 1 means geometric failures, 2 means invalid input or unsupported data. A successful list command alone does not measure anything.
- Use ordinary embedded FLOAT VEC3 positions without compression, sparse accessors, morphs, skinning or GPU instances. It considers all position entries, including unused vertices. Remove loose points. For animation or unsupported features bake a static verification copy at relevant states or measure evaluated world vertices in the native tool. Check the real delivery artifact separately after any compression, conversion or optimization.

## Match the views

1. Reconstruct camera poses using fixed architecture. Match field of view, aspect ratio, image crop, horizon, eye height, vanishing directions and near/far occlusion. Keep the same lens correction on reference and render. Fit walls and openings before moving objects.
2. Render the matched view and compare with an aligned overlay or side by side. Check junctions, outline and visible negative space, then detail crops. If near and far features disagree in opposite directions, revisit focal length and camera position. If the shell matches but one item fails, revisit its plane, origin, size and margins.
3. Inspect from a held-out angle and the reverse direction. Include the backs of visible furniture, door trim from each room, opposite walls, foot of stairs and roof seams. Walk each route. Look for wrong counts, mirrored groups, open corners, doubled seams, floating cables, missing supports, clipping or flicker.
4. For a correction, capture comparable before/after views. Update the generating parameter or parent transform, rebuild and repeat the failing measurement. Verify unaffected neighbors, saved views and interactions.
5. Reopen the output from a clean location using the target renderer. Confirm textures resolve without private absolute paths. Check the intended default view, materials, normals, lighting, navigation, console errors and responsiveness. Inspect both mobile and desktop if required by the viewer.

## Deliver the result

Package only requested artifacts. Keep editable source, dependencies and allowed texture files portable. Exclude raw walkthroughs, drawings, working crops, thumbnails containing private material, keys and personal paths. Check packed resources, object names, metadata and embedded images too. A private house model itself can be sensitive. Public release needs separate authorization.

Provide the actual files or working viewer, a small number of useful previews, and a compact account of coverage, scale anchors, independent checks, key differences from the drawing and remaining estimates. State what could not be inspected. Present inferred dimensions as visual estimates. For critical real-world fit, identify the few measurements requiring on-site confirmation.
