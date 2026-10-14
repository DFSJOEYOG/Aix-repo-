---
name: photaix-brush-masks
description: Implement and repair PhotoAIX brush drawing, object removal, recoloring and local selection. Use when the whole photo disappears, a brush is missing, masks drift with zoom, or edits affect unselected pixels.
---

# Preserve the image while editing a mask

1. Keep immutable original pixels, current committed pixels, selection mask and visual overlay separate. Never use the overlay canvas as the exported photo.
2. On selecting Remove or Color, show the brush cursor, size, softness, erase, undo and clear. Show color/intensity for tinting. Disable Apply until input and a nonempty mask are ready.
3. Bind pointer events and pointer capture to the drawable surface; release on up/cancel. Prevent touch page scroll only while interacting with the canvas. Keep ordinary page scrolling elsewhere.
4. Map client coordinates through the canvas bounding rectangle and inverse pan/zoom/image transform into native image coordinates. Account for letterboxing, rotation and device pixel ratio exactly once. Store normalized or native mask coordinates.
5. Define the app mask as white=edit, black=preserve. Convert to the provider's required representation explicitly. A transparent display overlay is not automatically a valid grayscale worker mask.
6. Validate matching native image/mask size, finite coordinates, coverage and orientation. Reject an empty mask without submitting or altering the image. Never default to an all-white mask.
7. For removal, produce a filled candidate then composite only inside the selected/feathered area. Do not implement removal by making pixels transparent or calling the asset-delete action.
8. Preserve original alpha unless the chosen operation explicitly changes transparency. Copy unmasked bytes unchanged; account for premultiplied alpha when blending at edges.
9. For tinting, retain local shading/texture and change only selected pixels. Keep manual selection functional without hair segmentation.
10. For crop/rotate/resize, either reproject the mask correctly or clear it with an explanation.

Validate: click without drawing; one dot; continuous drag; erase; undo; transparent PNG; resized/zoomed image; pointer cancellation; touch; failed worker response. Compare all unselected pixels before and after, not only a sample. Keep the previous valid image on failure.
