# Part 3 static render sources

The images are unchanged copies of standalone full-resolution render files.

## Joint depth of field and camera motion blur (S4)

Ours uses dof16 + mbcam32, R=2, 64 accumulated frames, and seed 17. The camera shift is 32 output pixels at the focus plane. Each reference uses 512 joint Sobol lens and shutter samples.

The examples cover an indoor tabletop with depth layers (bonsai c183), an outdoor foreground and woodland (stump c019), and a living room across near and far objects (room c000).

Source run: `D:/CG-Experiments/runs/08_sampling_joint_five_real_scenes_2026-12-10`.

| File | Resolution | Source path within run |
|---|---:|---|
| `01_joint_dof_motion_blur/bonsai_c183_dof16_mbcam32_ours_s4_64f_seed17.png` | 1920 × 1280 | `bonsai/gps/bonsai_c183_dof16_S4_s17_f64.png` |
| `01_joint_dof_motion_blur/bonsai_c183_dof16_mbcam32_joint_reference_512samples.png` | 1920 × 1280 | `bonsai/joint_ref/bonsai_c183_dof16_mbcam32.png` |
| `01_joint_dof_motion_blur/stump_c019_dof16_mbcam32_ours_s4_64f_seed17.png` | 1920 × 1273 | `stump/gps/stump_c019_dof16_S4_s17_f64.png` |
| `01_joint_dof_motion_blur/stump_c019_dof16_mbcam32_joint_reference_512samples.png` | 1920 × 1273 | `stump/joint_ref/stump_c019_dof16_mbcam32.png` |
| `01_joint_dof_motion_blur/room_c000_dof16_mbcam32_ours_s4_64f_seed17.png` | 1920 × 1279 | `room/gps/room_c000_dof16_S4_s17_f64.png` |
| `01_joint_dof_motion_blur/room_c000_dof16_mbcam32_joint_reference_512samples.png` | 1920 × 1279 | `room/joint_ref/room_c000_dof16_mbcam32.png` |

## Full GPU implementation (G0)

The selected dof16 views show auditorium seating and distance layers, a colorful playroom, and fine plant detail against a lighthouse facade. G0 uses R=2 with warp compaction, 64 accumulated frames, seed 17, and 2× internal supersampling. These files are from the December RTX 3060 ablation run.

Source run: `D:/CG-Experiments/runs/11_gpu_ablation_five_scenes_2026-12-10`.

| File | Resolution | Source path within run |
|---|---:|---|
| `02_g0_full_implementation/auditorium_c019_dof16_g0_64f_seed17.png` | 1920 × 1062 | `auditorium/G0/auditorium_c019_dof16.png` |
| `02_g0_full_implementation/playroom_c117_dof16_g0_64f_seed17.png` | 1920 × 1264 | `playroom/G0/playroom_c117_dof16.png` |
| `02_g0_full_implementation/lighthouse_c030_dof16_g0_64f_seed17.png` | 1920 × 974 | `lighthouse/G0/lighthouse_c030_dof16.png` |

## Historical object motion blur (optional)

Bicycle c170, mbobj32. The 32 px displacement applies to the scene object selection. Ours uses R=2 and 256 accumulated frames. The reference uses 128 shutter samples. These are the original full-resolution JPEGs from the 2026-10-28 A100 demo rendered with patch 0010. The renderer and run differ from the December static examples above.

Source directory: `C:/Users/rex/Desktop/CG/Graphics/results/demo/full/bicycle_c170_mbobj32`.

| File | Resolution | Source filename |
|---|---:|---|
| `04_object_motion_historical/bicycle_c170_mbobj32_ours_256f_historical.jpg` | 1920 × 1276 | `r2.jpg` |
| `04_object_motion_historical/bicycle_c170_mbobj32_reference_128shutter_samples_historical.jpg` | 1920 × 1276 | `ref.jpg` |
