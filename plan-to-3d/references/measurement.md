# Measurement and footage

## Evidence map

Keep a small private table or structured file beside the working scene. Use stable IDs across revisions. Record observations separately from decisions so a new measurement can update the model.

| Field | Record |
| --- | --- |
| Source | Local alias, sheet and detail or clip and time, revision, real observation vs old render |
| Location | Level, room, directed wall or support, camera side, visible neighboring opening |
| Item | ID, count, parent, visible edges, contact points, material cues, exclusions |
| Geometry | Reference plane and baseline, extents along it, depth, elevation, expected margins and gaps |
| Basis | Explicit user correction, dimensioned, measured in view, inferred, proposed or unseen |
| Check | Independent evidence, disagreement, confidence range, parameter to update |

For an as-built model, retain surveyed spans as scale anchors. Prefer the user's direct description and clear current observations for renovations, installed positions and finishes. A drawing can predate site changes. For a design model use the requested drawing revision. When two sources conflict, check date, viewpoint, wall face and units before changing geometry. Record unresolved alternatives locally. Ask one focused question only for consequential ambiguities the evidence cannot resolve.

## Extract the building

1. Read sheet titles, scales, units, levels, revision marks, legends and detail callouts. Separate site, floor, roof and reflected ceiling plans, elevations, sections, door/window schedules and services. Determine ceiling plan orientation from symbols. Do not mix scales across details.
2. Prefer explicit dimension strings and extension-line endpoints. In vector files inspect paths, layer visibility, clipping and text. For scans, render readable crops, deskew, check OCR against visible numerals and trace wall faces. Treat a printed scale as conditional on actual page size. Calibrate each resized, rotated or stretched image separately.
3. Choose a stable common datum at a structural intersection and a finished floor elevation. Work in metres. Convert once and record axis signs. Register levels with the same stair, shaft or column axes. Distinguish wall centreline, unfinished face, finished face and clear opening. Never add a wall thickness twice.
4. Solve long spans first. For a straight scan, metres per pixel equals known length divided by measured pixel run. Check a second nonparallel span and a separate unused span. With more anchors, fit a scaled rigid transform and examine residuals. Rectify scan distortion before tracing. Avoid warping a correct plan to make furniture fit.
5. Check full dimension chains including partitions against totals, diagonals and room closure. Compare net area as a secondary check. Use sections for slab depth, room height, sill, head, pitch and floor transitions. Check stair rise times riser count against floor-to-floor height. Record uncertain values as adjustable.
6. Build a connectivity map of rooms, doors, exterior faces and window groups. Label each directed wall A to B. In right-handed XY with Z up the plan left normal is (-dy, dx) divided by span. An upright observer standing on that side facing the wall sees B at screen left and A at screen right. Confirm with a physical feature on both sides.

## Review media twice

- On the first pass, cover every relevant photo and clip from entry to exit. Note cuts, pans, blind spots, reflections and changes of level. Mark wall-by-wall coverage. An evenly sampled sequence can miss a short turn. Inspect the beginning, end and each transition separately.
- To identify an unnamed room, rank candidates by door connections, order of openings, window widths and sill heights, structural returns, beams and visible adjacent spaces. Require two independent fixed cues where available. Confirm by tracing the route back. Mirrors reverse evidence. Furniture moves. Keep tied candidates unresolved.
- On the second pass, inspect sharp original frames on either side of each turn and revisit stills. Read full-height wall strips from floor to ceiling. Track continuous surfaces, interruptions, item counts and the gap beyond the last object. Use overlapping views to find items behind the camera. Do not count the same item again through a mirror or doorway.
- Record focal length changes and lens switching. Prefer a straight, distant, sharp view for ratios. Correct wide-angle curvature before using projective geometry. Use long straight lines to check residual distortion. Treat rolled shutters, moving objects, motion blur, stitched panoramas and digital zoom as sources of error.
- Keep observed brightness separate from material colour. Recover the relative palette from neutral references across images. A dark exterior in a recording alone does not establish a night scene.

Use available local video analysis or run the optional Python 3 helper with FFmpeg supporting `-fps_mode`. Paths here assume the skill folder as the command base. Resolve input and output paths in a separate private work directory. Use a new folder for each clip and pass.

~~~text
python scripts/sample_video.py input.mp4 work/overview --every 2
python scripts/sample_video.py input.mp4 work/detail --at 0.4 4.8 7.25
~~~

Use `--ffmpeg` for an explicit trusted executable. Overview JPEGs are at most 1280 pixels wide. Read their relative presentation times from `frames.json`. Detail PNGs use the original decoded resolution and record requested seek times in seconds. Check neighboring frames if a timestamp falls between frames. The helper samples visual data only. Review relevant commentary separately when accessible. Images can still contain private data even after stripping metadata. Never include these folders in a shared skill.

## Recover a size and its placement

Start with two finished endpoints of known separation L. Use an orthographic reference or rectify the plane containing the measured points. Use a signed coordinate along that span. On a rectified horizontal run with pixel coordinates a, b and object ends p, q in the same direction:

~~~text
u = (p - a) / (b - a)        v = (q - a) / (b - a)
width = (v - u) L             centre from A = (u + v) L / 2
margin at A = u L             margin at B = (1 - v) L
world centre = A + ((u + v) / 2) (B - A)
~~~

Add the measured support offset along the wall normal. Apply the same method vertically with a vertical reference. Include the frame or trim consistently. For a group, check both outer edges, individual widths and all gaps against the full run. Centre only on the evidenced span, which may be one cabinet bay or the unobstructed wall between returns.

For an oblique view use four corners of a real rectangle with known width and height. The bundled helper fits a planar projective transformation. It needs Python 3.8+ and no third-party modules. This synthetic test measures a line on a trapezoidal image of a rectangle:

~~~text
python scripts/fit_plane.py --size 5 3 --corners 100 0 300 0 400 200 0 200 --segment 100 100 300 100 --control 200 100 2.5 2
~~~

Use pixel pairs x right, y down, corners TL TR BR BL. Segment endpoints must lie in that same physical plane. Each optional `--control` gives an independent pixel point and known u,v metres from top left, v down. For a vertical rectangle, world elevation is top elevation minus v. The example returns 3.3333 m, two thirds of the width, with equal margins of 0.8333 m. The raw pixel ratio against the top edge would incorrectly suggest full width.

Check `outside_reference` and independent `control_errors_m`. Missing controls mean unknown accuracy. Four fitted corners always agree by construction. Re-pick ambiguous endpoints over their plausible pixel range, vary uncertain reference lengths and compare independent frames. Keep the plausible envelope and round to justified precision. A large disagreement calls for a new view or a revised correspondence.

## Subjects at a different depth

- For free furniture use a calibrated floor rectangle and true footprint contacts. Correct any inset from feet to upholstery. A bounding corner silhouetted above the floor cannot be projected as a floor contact.
- For parallel but offset faces, recover the actual face plane. Use a known feature on it or fit a camera from distributed architecture and intersect rays with that plane. For camera centre C, unit ray d, plane point P and normal n, use t = dot(P-C,n) / dot(d,n), point = C + t d. Reject near-parallel and behind-camera intersections.
- For unknown depth, use two separated viewpoints with known poses and intersect corresponding rays by least squares. Check positive depths, usable parallax and reprojection in a held-out view. Monocular results require metric alignment. For a single weak view bound the object with neighboring features and mark an estimate.
- Recover a path behind furniture by measuring perpendicular clear distances from protruding backs, curtains, plants and trim at several sections. Check that the gap connects at both ends. Test placement and depth before scaling the whole item.
- If only a relative layout is possible, keep a global scale parameter. A guessed appliance size or familiar door width is a hypothesis. Never present it as a surveyed reference.
