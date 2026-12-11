# Dynamic sequences

| MP4 preview | Full-resolution frames | Effect |
|---|---|---|
| [Bicycle accumulation](bicycle_c050_dof16_accumulation.mp4) | [7 PNGs](accumulation/bicycle_c050_dof16) | Bicycle c050, depth of field |
| [Truck accumulation](truck_c131_mbcam48_accumulation.mp4) | [7 PNGs](accumulation/truck_c131_mbcam48) | Truck c131, camera motion blur |
| [Focus pull](bicycle_c000_focus_pull.mp4) | [48 PNGs](focus_pull/bicycle_c000) | Bicycle c000, near-to-far focus |

Each accumulation sequence shares the same seed and progressive sample prefix at 1, 2, 4, 8, 16, 32, and 64 frames. The focus pull keeps the camera and aperture fixed, smoothly varies inverse focus distance from the near plane at 3.97 scene units to the far plane at 8.88 scene units, and uses 64 accumulated frames with the same seed at each position. The MP4s are headless-rendered previews. The frame directories contain clean native-resolution renders.
