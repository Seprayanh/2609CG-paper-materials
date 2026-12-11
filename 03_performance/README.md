# GPU timing and scaling

## Historical A100 scale benchmark

E8-S measured **98,111,264 Gaussians** on an **NVIDIA A100 80 GB** using the archived patch 0010 implementation of GPS with interleaved R=2. Its dataset was `bicycle` tiled 4 × 4 with degree-0 spherical harmonic color. Reported CUDA event times are the median over eight cameras of each camera's median over 32 measured frames after eight warm-up frames. Output width was 1920 px with 2× internal supersampling, one sample per pixel per progressive frame, and unclamped DoF and motion settings. The timings exclude the initial scene load and BVH construction.

| Scope | GPS pinhole | Ours · DoF | Ours · camera motion blur |
|---|---:|---:|---:|
| 98.1M Gaussians | 12.36 ms/frame | 18.67 ms/frame (1.51×) | 17.21 ms/frame (1.39×) |

`historical_a100/e8_ours_scaling.csv` contains the matched values for 6.13M, 24.53M, 55.19M and 98.11M Gaussians and a separate real-scene `truck` test. `a100_bicycle_scaling.svg` plots the four `bicycle` scales. The archived comparison plot and raw tables are in the same folder. The 98.1M test predates the Table 3 G0 ablation executable. Caption the 98.1M numbers with the A100 hardware and patch 0010 provenance. The 1.19–1.34× figures come from the smaller `bicycle` ×1 and `truck` cases. The matched overhead at 98.1M was 1.39–1.51×.

## Exact Table 3 G0 benchmark on RTX 3060

| Views | GPS pinhole (ms/frame) | G0 DoF (ms/frame) | G0 camera motion blur (ms/frame) | DoF / pinhole | Camera motion blur / pinhole |
|---|---:|---:|---:|---:|---:|
| Five Table 3 scenes, 15 views | 52.71 | 69.07 | 64.20 | 1.27× | 1.21× |
| `bicycle`, three views | 23.84 | 30.98 | 29.31 | 1.30× | 1.23× |

GPU times are the median of the per-view medians. Overheads are medians of paired per-view ratios. On the 15 Table 3 views, paired ratios range from 1.14× to 1.33× for DoF and from 1.15× to 1.31× for camera motion blur.

`local_rtx3060/previous_g0_ablation_timings.csv` preserves existing timings for the 15 Table 3 views on an RTX 3060, with G0 stage profiling enabled. These are DoF-only measurements. The median of the 15 per-view GPU medians is 67.36 ms/frame, with a 30.30–84.79 ms/frame range.

`local_rtx3060/previous_g0_provenance.json` records the Table 3 executable SHA-256 `cea5af6746541220e9bc6ec0b274fcaf2dcde20b6f1ae7869d3521ab0fb7f040`. `run_performance.py` verifies this signature before running the matched protocol. The new run uses 32 measured frames after eight warm-up frames with stage profiling and image export disabled. Each view uses a common camera, width, background, seed, sample count, and supersampling across GPS pinhole, G0 DoF, and G0 camera motion blur. Output size is 1920 px wide, with height following each scene's aspect ratio. The scene-scale curve uses the same three `bicycle` cameras, degree-0 PLY format, and Morton load ordering at every point. The real-scene runs use the original Table 3 BVH load ordering.

Each completed job stores its raw JSON alongside its validated per-view timing in `checks.json`. `run_performance.py collect` writes per-view and per-scene CSV summaries from these results.

## G0 scaling curve on RTX 3060

| Tiled bicycle Gaussians | GPS pinhole (ms/frame) | G0 DoF (ms/frame) | G0 camera motion blur (ms/frame) |
|---:|---:|---:|---:|
| 6,131,954 | 16.63 | 20.41 | 20.05 |
| 12,263,908 | 20.06 | 25.40 | 24.97 |
| 24,527,816 | 24.70 | 33.77 | 31.85 |

The [G0 vector chart](local_rtx3060/rtx3060_bicycle_scaling.svg) uses the [local scaling summary](local_rtx3060/tile_scaling_summary.csv). The [historical A100 vector chart](historical_a100/a100_bicycle_scaling.svg) uses the archived E8-S data. The render script regenerates the synthetic point clouds for a rerun.

## Local memory preflight

The local RTX 3060 has 12 GiB VRAM. Its WSL environment reports 7.70 GiB RAM and a 2 GiB swap allocation. The SH-enabled G0 loader allocates approximately 21.56 GiB for the 98.1M CPU Gaussian records before sorting or uploading the model. The 55.2M and 98.1M G0 jobs stopped at memory preflight. The package uses archived A100 evidence for those two workloads. The loader estimate uses the 236 bytes per record in `Graphics/third_party/gaussian-point-splatting/src/core/gaussians/gaussian_types.cuh` and the `gaussians.resize(count)` allocation in `gaussian_loader.cu`. [55.2M preflight](local_rtx3060/tile_scaling/bicycle_dc_x9/memory_gate.json) · [98.1M preflight](local_rtx3060/tile_scaling/bicycle_dc_x16/memory_gate.json)
