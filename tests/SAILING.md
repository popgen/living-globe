# Sailing checks

Run `npm install --no-save three@0.160.0` in a temporary checkout, then `node --test tests/sailing.cjs`. The application itself needs no build or npm packages.

## Browser checks

1. Open index.html, choose Laguna Azul, Peru. If a panorama loads, select **Drawn 3D model of this spot**. Wait for the water and tree cover. The boat should appear automatically near open water. The egret and pond plants load from iNaturalist when available.
2. Click **Board ship**. Hold W or **Hold to sail**, steer with A/D or Port/Starboard. S reverses. The camera follows the ship. Test the shore boundary and release the controls.
3. Choose **Return to shore**. Confirm the original walking position, then exit and enter again. Check for duplicate controls.
4. Repeat on the Pacific coast near Lima (-12.1336, -77.0365). The loaded area ends before the edge of the terrain mesh. There is no automatic tile streaming while sailing.
5. Test inland terrain and check for false water detections. Flat DEM cells can misclassify level land. Sparse imagery, poor depth coverage or a missing tile can affect coast placement.
