"""Reproduce the paper's individual motion renders and dynamic assets locally."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np


PROTOCOL = Path(__file__).resolve().parent
PACKAGE = PROTOCOL.parent
GRAPHICS = PACKAGE.parent / "Graphics"
RUNS = Path("/mnt/d/CG-Experiments/runs")
TOOLS = Path.home() / "cg-experiments"
BINARY = TOOLS / "gpu-ablation-2026-12-10/gps_headless_ablation"
FRAMES = (1, 2, 4, 8, 16, 32, 64)
WIDTH = 1920

sys.path.insert(0, str(GRAPHICS))
from eval.make_jobs import resolve_effect, sample_means_opacity, visible_depths, weighted_quantile
from reference.cameras import gps_camera, load_cameras_json


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def accumulate(jobs, outputs, prefix, base, directory):
    for count in FRAMES:
        name = f"{prefix}_f{count:02d}"
        jobs.append(dict(base, name=name, frames=count))
        outputs[name] = directory


def render(scene):
    models = GRAPHICS / "data/models"
    model = models / scene
    cameras_file = model / "cameras.json"
    cameras = load_cameras_json(str(cameras_file))
    templates = read(RUNS / "03_ours_bicycle_dof16_2026-12-10/jobs_gps.json")["jobs"]
    defaults = dict(templates[0], profile_stages=False, save_pfm=False, save_png=True)
    defaults.pop("dof")
    camera_index = {"bicycle": 0, "truck": 131, "train": 94}[scene]
    camera = gps_camera(cameras[camera_index], WIDTH, size_from=cameras[0])
    xyz, opacity, _ = sample_means_opacity(str(model))
    depths, weights = visible_depths(xyz, opacity, camera)
    effect = {"motion": {"camera_shift_px": 48, "motion_max_px": 0}}
    motion, resolved = resolve_effect(effect, camera, depths, weights)
    if scene == "bicycle":
        legacy = read(GRAPHICS / "results/mb_ablation/resolved.json")["mb_ablation_bicycle_c000_mbcam48"]
        shift = legacy["camera_shift_world"]
        motion["motion"]["shutter_open_camera"]["position"] = (
            camera.c2w[:3, 3] + shift * camera.c2w[:3, 0]
        ).tolist()
        resolved.update(legacy)

    prefix = f"{scene}_c{camera_index:03d}_ours_mbcam48"
    motion_base = dict(defaults, camera_index=camera_index, **motion)
    motion_job = dict(motion_base, name=f"{prefix}_f64")
    gallery = PACKAGE / "02_part3" / "03_camera_motion_blur"
    jobs = [motion_job]
    outputs = {motion_job["name"]: gallery}
    resolved_by_case = {prefix: resolved}
    dynamic = PACKAGE / "04_dynamic"
    if scene == "bicycle":
        view = next(job for job in templates if job["camera_index"] == 50 and job["seed"] == 17)
        dof_base = dict(defaults, camera_index=50, dof=view["dof"])
        accumulate(jobs, outputs, "bicycle_c050_dof16", dof_base,
                   dynamic / "accumulation" / "bicycle_c050_dof16")

        near, far = (weighted_quantile(depths, weights, q) for q in (0.20, 0.80))
        focus_optics = templates[0]["dof"]
        focus_metadata = dict(near=near, far=far, aperture_radius=focus_optics["aperture_radius"],
                              camera_index=0, frames_per_focus_position=64, seed=17)
        resolved_by_case["bicycle_c000_focus_pull"] = focus_metadata
        parameters = np.linspace(0, 1, 48)
        for number, parameter in enumerate(parameters):
            eased = float((1 - np.cos(np.pi * parameter)) / 2)
            focus = 1 / ((1 - eased) / near + eased / far)
            name = f"focus_{number:03d}"
            optics = dict(focus_optics, focus_distance=focus)
            jobs.append(dict(defaults, name=name, camera_index=0, dof=optics))
            outputs[name] = dynamic / "focus_pull" / "bicycle_c000"

        object_index = 170
        object_camera = gps_camera(cameras[object_index], WIDTH, size_from=cameras[0])
        depths, weights = visible_depths(xyz, opacity, object_camera)
        effect = {"motion": {"object": {"auto_center": True, "half_size_frac": 0.15, "shift_px": 32},
                             "motion_max_px": 0}}
        config, values = resolve_effect(effect, object_camera, depths, weights)
        name = "bicycle_c170_ours_mbobj32_f64"
        resolved_by_case[name] = values
        jobs.append(dict(defaults, camera_index=object_index, name=name, **config))
        outputs[name] = PACKAGE / "02_part3" / "04_object_motion_blur"
    if scene == "truck":
        accumulate(jobs, outputs, "truck_c131_mbcam48", motion_base,
                   dynamic / "accumulation" / "truck_c131_mbcam48")

    manifest = PROTOCOL / f"{scene}_jobs.json"
    write(manifest, {"jobs": jobs, "resolved": resolved_by_case})
    print(f"{scene}: {len(jobs)} jobs", flush=True)
    with TemporaryDirectory(prefix=f"{scene}_", dir=PROTOCOL) as temp:
        staging = Path(temp)
        command = [str(BINARY), "--model-path", str(model), "--camera-path", str(cameras_file),
                   "--set-target-width", str(WIDTH), "--samples-per-pixel", "1",
                   "--supersampling-factor", "2", "--jobs", str(manifest), "--out-dir", str(staging)]
        with (PROTOCOL / f"{scene}_render.log").open("w", encoding="utf-8") as log:
            subprocess.run(command, env=dict(os.environ, GPS_GPU_ABLATION="G0"), cwd=GRAPHICS,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
        reports = {}
        for job in jobs:
            name = job["name"]
            report = read(staging / f"{name}.json")
            for field, expected in {"frames": job["frames"], "run_seed": 17, "interleave": 2,
                                    "frame_sampler": "ld_fixed_jitter", "compacted_kernel": True}.items():
                if report.get(field) != expected:
                    raise ValueError(f"{name}: {field}={report.get(field)!r}, expected {expected!r}")
            reports[name] = {"frame_seeds": report["frame_seeds"], "frames": report["frames"],
                             "run_seed": report["run_seed"], "effects": report["effects"]}
        for checkpoint_prefix in ("bicycle_c050_dof16", "truck_c131_mbcam48"):
            last = f"{checkpoint_prefix}_f64"
            if last in reports:
                seeds = reports[last]["frame_seeds"]
                for count in FRAMES:
                    if reports[f"{checkpoint_prefix}_f{count:02d}"]["frame_seeds"] != seeds[:count]:
                        raise ValueError(f"{checkpoint_prefix}: sample sequences do not share a prefix")
        write(PROTOCOL / f"{scene}_render_report.json", reports)
        for name, target in outputs.items():
            target.mkdir(parents=True, exist_ok=True)
            (staging / f"{name}.png").replace(target / f"{name}.png")


if __name__ == "__main__":
    for requested_scene in sys.argv[1:]:
        render(requested_scene)
