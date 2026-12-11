# Part 1 stills

The archived full-resolution PNGs are byte-for-byte copies of the source files. The camera-motion still was rerendered with the current G0 implementation.
The room crops use half-open coordinates `[250, 703, 826, 1087]` in the original top-down image.
The native crops reproduce the archived comparison panels after the same display downsampling.

| File | Resolution | Use | Original |
|---|---:|---|---|
| [bicycle_c000_ours_dof16_f64_seed17.png](bicycle_c000_ours_dof16_f64_seed17.png) | 1920 × 1276 | S0 title background and S1 depth of field | [bicycle_c000_dof16_ours_s17_f64.png](D:/CG-Experiments/runs/03_ours_bicycle_dof16_2026-12-10/gps/bicycle_c000_dof16_ours_s17_f64.png) |
| [bicycle_c050_dof_gaussian_dof16.png](bicycle_c050_dof_gaussian_dof16.png) | 1920 × 1276 | S3 DoF-Gaussian comparison | [official_dof_gaussian.png](D:/CG-Experiments/runs/02_dof_gaussian_bicycle_dof16_2026-12-10/samples/bicycle_c050_dof16/official_dof_gaussian.png) |
| [bicycle_c050_per_gaussian_blur_dofgs_style_dof16.png](bicycle_c050_per_gaussian_blur_dofgs_style_dof16.png) | 1920 × 1276 | S3 per-Gaussian blur example (DOF-GS-style) | Rendered with Graphics `eval/baselines/dofgs_gsplat.py` |
| [bicycle_c050_thin_lens_reference_dof16_n256.png](bicycle_c050_thin_lens_reference_dof16_n256.png) | 1920 × 1276 | S3 and S5 reference | [reference.png](D:/CG-Experiments/runs/03_ours_bicycle_dof16_2026-12-10/samples/bicycle_c050_dof16/reference.png) |
| [bicycle_c050_ours_dof16_f64_seed17.png](bicycle_c050_ours_dof16_f64_seed17.png) | 1920 × 1276 | S5 Ours | [bicycle_c050_dof16_ours_s17_f64.png](D:/CG-Experiments/runs/03_ours_bicycle_dof16_2026-12-10/gps/bicycle_c050_dof16_ours_s17_f64.png) |
| [room_c000_s1_dof16_f16_seed17.png](room_c000_s1_dof16_f16_seed17.png) | 1920 × 1279 | S4 low-frame sampling example | [room_c000_dof16_S1_s17_f16.png](D:/CG-Experiments/runs/08_sampling_joint_five_real_scenes_2026-12-10/room/gps/room_c000_dof16_S1_s17_f16.png) |
| [room_c000_thin_lens_reference_dof16_n256.png](room_c000_thin_lens_reference_dof16_n256.png) | 1920 × 1279 | S4 optional reference | [reference.png](D:/CG-Experiments/runs/04_thin_lens_references_20_scenes_2026-12-10/room/room_c000_dof16/reference.png) |
| [room_c000_s3_dof16_f16_seed17.png](room_c000_s3_dof16_f16_seed17.png) | 1920 × 1279 | S4 optional R2 low-discrepancy comparison | [room_c000_dof16_S3_s17_f16.png](D:/CG-Experiments/runs/08_sampling_joint_five_real_scenes_2026-12-10/room/gps/room_c000_dof16_S3_s17_f16.png) |
| [bicycle_c000_3dgs_pinhole.png](bicycle_c000_3dgs_pinhole.png) | 1920 × 1276 | S1 pinhole | [bicycle_c000_dof16.png](D:/CG-Experiments/runs/12_five_method_dof16_2026-12-10/bicycle/3dgs/bicycle_c000_dof16.png) |
| [bicycle_c000_ours_mbcam48_f64.png](bicycle_c000_ours_mbcam48_f64.png) | 1920 × 1276 | S1 pure camera motion | [Rerender settings](../05_render_protocol/bicycle_jobs.json) |
| [room_c000_s1_dof16_f16_seed17_crop.png](room_c000_s1_dof16_f16_seed17_crop.png) | 576 × 384 | S4 low-frame sampling crop | [room_c000_dof16_S1_s17_f16.pfm](D:/CG-Experiments/runs/08_sampling_joint_five_real_scenes_2026-12-10/room/gps/room_c000_dof16_S1_s17_f16.pfm) |
| [room_c000_thin_lens_reference_dof16_n256_crop.png](room_c000_thin_lens_reference_dof16_n256_crop.png) | 576 × 384 | S4 reference crop | [reference.pfm](D:/CG-Experiments/runs/04_thin_lens_references_20_scenes_2026-12-10/room/room_c000_dof16/reference.pfm) |
| [room_c000_s3_dof16_f16_seed17_crop.png](room_c000_s3_dof16_f16_seed17_crop.png) | 576 × 384 | S4 optional R2 low-discrepancy crop | [room_c000_dof16_S3_s17_f16.pfm](D:/CG-Experiments/runs/08_sampling_joint_five_real_scenes_2026-12-10/room/gps/room_c000_dof16_S3_s17_f16.pfm) |
