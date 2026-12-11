# Paper materials

| Folder | Contents |
|---|---|
| [01_part1](01_part1/sources.md) | Six requested full-resolution stills, the optional S3 view, both additional bicycle c000 stills, and native-resolution room foreground crops. |
| [02_part3](02_part3/static_sources.md) | Three S4 scenes with paired references, three G0 gallery images, three standalone camera-motion renders, and one object-motion example. |
| [03_performance](03_performance/README.md) | Matched G0 timing on RTX 3060, scaling measurements, and separately labeled historical A100 evidence. |
| [04_dynamic](04_dynamic/README.md) | Two 7-step frame accumulation sequences and a 48-position focus pull. Each includes full-resolution PNGs and an MP4 preview. |
| [05_render_protocol](05_render_protocol) | Job settings, rendering logs, and checked frame seeds for the new imagery. |

## Figure labels

- **Image-space DoF [15]** refers to Shen et al., *DoF-Gaussian*. The method scatters pixel colors based on the circle of confusion after rasterization.
- **Per-Gaussian blur [17]** refers to Wang et al., *DOF-GS*. Reference [16], *Cinematic Gaussians*, is another method in the same category.

## New motion-blur stills

The three camera-motion examples use a 48-pixel shutter displacement at the measured median visible depth. They have zero aperture blur. Bicycle c000 reuses the archived `mbcam48` shutter translation, with the current G0 renderer and seed 17. The other gallery views were selected from the approved truck and train comparisons. All new motion stills use R=2, 64 frames, seed 17, and 2× internal supersampling.

- [Bicycle c000](02_part3/03_camera_motion_blur/bicycle_c000_ours_mbcam48_f64.png)
- [Truck c131](02_part3/03_camera_motion_blur/truck_c131_ours_mbcam48_f64.png)
- [Train c094](02_part3/03_camera_motion_blur/train_c094_ours_mbcam48_f64.png)
- [Bicycle c170 object motion](02_part3/04_object_motion_blur/bicycle_c170_ours_mbobj32_f64.png) uses an object-region displacement of 32 pixels at its reference depth. [Historical reference for this view](02_part3/04_object_motion_historical/bicycle_c170_mbobj32_reference_128shutter_samples_historical.jpg)

## Performance evidence

The archived 98.1M result uses synthetic tiled copies of the bicycle model and the October A100 implementation. The local 12 GiB RTX 3060 cannot remeasure 98.1M with the same protocol. Use the [performance report](03_performance/README.md) to distinguish verified current-G0 results from the historical run when citing hardware, timing, or the maximum tested scale.
