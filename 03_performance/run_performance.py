"""Freeze inputs and audit exact G0/Pinhole timing for the local paper package."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LOCAL = HERE / "local_rtx3060"
PROVENANCE = "rtx3060_timing_metadata.json"
BIN_ROOT = Path("/home/rex/cg-experiments")
RENDERER = BIN_ROOT / "gpu-ablation-2026-12-10/gps_headless_ablation"
RENDERER_WRAPPER = BIN_ROOT / "tools/bin/cg-env"
if sys.platform == "win32":
    PROJECT = Path("C:/Users/rex/Desktop/CG/Graphics")
    RUNS = Path("D:/CG-Experiments/runs")
else:
    PROJECT = Path("/mnt/c/Users/rex/Desktop/CG/Graphics")
    RUNS = Path("/mnt/d/CG-Experiments/runs")
G0_PREVIOUS = RUNS / "11_gpu_ablation_five_scenes_2026-12-10"
REFERENCES = RUNS / "04_thin_lens_references_20_scenes_2026-12-10"
SUMMARY = PROJECT / "results/dof16/gpu_ablation_g0_g3/summary.json"
POINT_PATH = Path("point_cloud/iteration_30000/point_cloud.ply")
SCENES = ("drjohnson", "playroom", "auditorium", "courthouse", "lighthouse", "bicycle")
MODES = ("pinhole", "dof16", "mbcam48")
TILES = {1: (1, 1), 2: (2, 1), 4: (2, 2), 9: (3, 3), 16: (4, 4)}
# Degree-0 PLY files still expand into the renderer's SH-enabled CPU records.
# The thresholds include room for the Morton sort, CUDA runtime and workspace.
MEMORY_RESERVE_GIB = {1: (2.5, 4.0), 2: (4.0, 5.0), 4: (6.3, 7.0),
                      9: (14.0, 10.5), 16: (24.0, 13.0)}


def load(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(2**21), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ply_vertices(path):
    with path.open("rb") as f:
        for line in f:
            if line.startswith(b"element vertex "):
                return int(line.split()[2])
            if line.strip() == b"end_header":
                break
    raise ValueError(f"No vertex count in {path}")


def expected_model_name(name):
    return PROJECT / "data/models" / name


def scripts_model(name):
    return LOCAL / "synthetic" / name if name.startswith("bicycle_dc_x") else expected_model_name(name)


def prepare(name, only_modes=MODES):
    tiled = name.startswith("bicycle_dc_x")
    source = "bicycle" if tiled else name
    model = scripts_model(name)
    camera_model = expected_model_name(source)
    camera_file = camera_model / "cameras.json"
    cameras = sorted(load(camera_file), key=lambda c: c["id"])
    path = (REFERENCES / source / "jobs_dof16.json" if source == "bicycle"
            else G0_PREVIOUS / source / "views_dof16.json")
    views = load(path)["jobs"]
    if source == "bicycle":
        assert [v["camera_index"] for v in views] == [0, 50, 100]
    elif len(views) != 3:
        raise ValueError(f"Expected three cameras for {name}.")
    template_path = G0_PREVIOUS / "drjohnson/G0/jobs.json"
    template = load(template_path)["jobs"][0]
    variants = []
    for index, view in enumerate(views):
        camera_index = view["camera_index"]
        camera = cameras[camera_index]
        source_position = camera["position"]
        rotation = camera["rotation"]
        amount = 48 * view["dof"]["focus_distance"] / view["fx_pixels"]
        open_position = [a + amount * r[0] for a, r in zip(source_position, rotation)]
        base = dict(template, camera_index=camera_index, frames=32, warmup_frames=8,
                    background=view["background"], save_pfm=False, save_png=False,
                    save_depth=False, profile_stages=False)
        base.pop("dof")
        # Alternate the order by camera so one mode does not always run first.
        mode_order = only_modes[index % len(only_modes):] + only_modes[:index % len(only_modes)]
        for mode in mode_order:
            job = dict(base, name=f"{name}_c{camera_index:03d}_{mode}")
            if mode == "dof16":
                job["dof"] = view["dof"]
            elif mode == "mbcam48":
                job["motion"] = {"shutter_open_camera": {"position": open_position, "rotation": rotation},
                                 "motion_max_px": 0}
            variants.append(job)
    out = LOCAL / ("tile_scaling" if tiled else "matched_scenes") / name
    save(out / "jobs.json", {"jobs": variants})
    return out, model, camera_file, views, variants


def gpu_snapshot():
    keys = "uuid,name,memory.total,memory.free,driver_version"
    values = subprocess.check_output(["nvidia-smi", f"--query-gpu={keys}", "--format=csv,noheader,nounits"],
                                     text=True).strip().splitlines()
    if len(values) != 1:
        raise RuntimeError("Refusing to assume a GPU index on a multi-GPU host.")
    uuid, name, total, free, driver = [v.strip() for v in values[0].split(",")]
    memory = {line.split(":", 1)[0]: int(line.split()[1]) / 2**20
              for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines()
              if line.startswith(("MemAvailable:", "MemTotal:", "SwapTotal:"))}
    return {"uuid": uuid, "name": name, "total_gpu_mib": int(total), "free_gpu_mib": int(free),
            "available_host_gib": memory["MemAvailable"], "total_host_gib": memory["MemTotal"],
            "total_swap_gib": memory["SwapTotal"], "driver": driver}


def create_tile(copies, model):
    if (model / POINT_PATH).is_file():
        if ply_vertices(model / POINT_PATH) != 6131954 * copies:
            raise RuntimeError(f"Unexpected existing tile at {model}.")
        return
    nx, nz = TILES[copies]
    stage = model.with_name(model.name + "_staging")
    if stage.exists():
        raise RuntimeError(f"Inspect interrupted stage {stage} before retrying.")
    subprocess.run([sys.executable, "-B", str(PROJECT / "eval/tools/replicate_scene.py"),
                    str(expected_model_name("bicycle")), "--grid", str(nx), str(nz),
                    "--drop-sh", "--out", str(stage)], check=True)
    if ply_vertices(stage / POINT_PATH) != 6131954 * copies:
        raise RuntimeError(f"Unexpected vertex count after creating {stage}.")
    stage.rename(model)


def audit_reports(out, views, jobs, binary_hash, gaussians):
    sizes = {v["camera_index"]: [v["width"], v["height"]] for v in views}
    pairs = {}
    result = []
    for job in jobs:
        path = out / (job["name"] + ".json")
        report = load(path)
        c = job["camera_index"]
        effect = report["effects"]
        mode = job["name"].split("_")[-1]
        assert report["camera_index"] == c and report["resolution"] == sizes[c], path
        assert report["frames"] == 32 and report["warmup_frames"] == 8, path
        assert report["run_seed"] == 17 and report["samples_per_pixel"] == 1, path
        assert report["supersampling_factor"] == 2 and report["interleave"] == 2, path
        assert report["frame_sampler"] == "ld_fixed_jitter", path
        assert report["compacted_kernel"] == (mode != "pinhole"), path
        assert effect["dof_enabled"] == (mode == "dof16") and effect["camera_motion_blur"] == (mode == "mbcam48"), path
        assert not effect["object_motion"] and effect["motion_max_px"] == 0 and effect["coc_max_px"] == 0, path
        if mode == "dof16":
            for key in ("focus_distance", "aperture_radius"):
                assert math.isclose(effect[key], job["dof"][key], rel_tol=1e-6), path
        for key in ("gpu", "wall"):
            frames = report[f"{key}_ms"]
            assert len(frames) == 32 and all(math.isfinite(v) and v > 0 for v in frames), path
        assert report["frame_seeds"] == pairs.setdefault(c, report["frame_seeds"]), path
        result.append({"scene": out.name, "gaussians": gaussians, "camera_index": c, "mode": mode,
                       "gpu_ms_median": report["gpu_ms_median"], "wall_ms_median": report["wall_ms_median"],
                       "gpu_mem_used_mb": report["gpu_mem_used_mb"], "binary_sha256": binary_hash,
                       "report": path.relative_to(LOCAL).as_posix()})
    if any(len([r for r in result if r["mode"] == mode]) != len(views) for mode in {r["mode"] for r in result}):
        raise ValueError(f"Missing frame timings for at least one camera at {out}.")
    return result


def render(names, copies, modes):
    expected = load(SUMMARY)["binary_sha256"]
    binary_hash = sha256(RENDERER)
    if binary_hash != expected:
        raise RuntimeError(f"Renderer hash changed. Got {binary_hash}; expected recorded G0 {expected}.")
    snapshot = gpu_snapshot()
    save(LOCAL / PROVENANCE, dict(snapshot, binary_sha256=binary_hash, gpu_ablation_mode="G0"))
    for name in names + [f"bicycle_dc_x{count}" for count in copies]:
        out, model, camera_file, views, jobs = prepare(name, modes)
        tiled = "_dc_x" in name
        if tiled:
            count = int(name.rsplit("x", 1)[1])
            ram, vram = MEMORY_RESERVE_GIB[count]
            gpu = gpu_snapshot()
            if gpu["available_host_gib"] < ram or gpu["free_gpu_mib"] < vram * 1024:
                save(out / "memory_gate.json", {"status": "skipped_preflight", "available": gpu,
                                                "required_host_gib": ram, "required_gpu_gib": vram,
                                                "cpu_gaussian_records_gib": 236 * 6131954 * count / 2**30})
                print(f"Skip {name}, insufficient preflight headroom.", flush=True)
                continue
            create_tile(count, model)
        gaussians = ply_vertices(model / POINT_PATH)
        command = [str(RENDERER_WRAPPER), "gps", str(RENDERER), "--model-path", str(model),
                   "--camera-path", str(camera_file), "--set-target-width", "1920", "--samples-per-pixel", "1",
                   "--supersampling-factor", "2", "--jobs", str(out / "jobs.json"), "--out-dir", str(out)]
        if tiled:
            # Keep one load order across the scale curve and avoid SAH BVH load staging.
            command.append("--sort-morton-order")
        log = out / "timing.log"
        with log.open("w", encoding="utf-8") as f:
            f.write("GPS_GPU_ABLATION=G0 " + " ".join(command) + "\n")
            f.flush()
            completed = subprocess.run(command, stdout=f, stderr=subprocess.STDOUT,
                                       env=dict(os.environ, GPS_GPU_ABLATION="G0"))
        if completed.returncode:
            raise RuntimeError(f"GPU renderer returned {completed.returncode}. See {log}.")
        report = audit_reports(out, views, jobs, binary_hash, gaussians)
        save(out / "checks.json", {"rows": report, "gas_count": gaussians, "binary_sha256": binary_hash})
        print(f"Verified {out.name}: {len(report)} groups of 32 GPU frames.", flush=True)


def csv_out(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def collect():
    for group in ("matched_scenes", "tile_scaling"):
        rows = [r for p in sorted((LOCAL / group).glob("*/checks.json")) for r in load(p)["rows"]]
        if not rows:
            continue
        csv_out(LOCAL / f"{group}_per_view.csv", rows)
        summaries = []
        for name in dict.fromkeys(r["scene"] for r in rows):
            scene = [r for r in rows if r["scene"] == name]
            pin_times = {r["camera_index"]: r["gpu_ms_median"] for r in scene if r["mode"] == "pinhole"}
            if not pin_times:
                raise ValueError(f"Missing paired pinhole times for {name}.")
            for mode in MODES:
                selected = [r for r in scene if r["mode"] == mode]
                if not selected:
                    continue
                summaries.append({"scene": name, "gaussians": selected[0]["gaussians"], "mode": mode,
                                  "num_views": len(selected),
                                  "gpu_ms_median_of_view_medians": statistics.median(r["gpu_ms_median"] for r in selected),
                                  "wall_ms_median_of_view_medians": statistics.median(r["wall_ms_median"] for r in selected),
                                  "ratio_median_of_per_view_pairs": statistics.median(
                                      r["gpu_ms_median"] / pin_times[r["camera_index"]] for r in selected)})
        csv_out(LOCAL / f"{group}_summary.csv", sorted(summaries, key=lambda r: (r["gaussians"], MODES.index(r["mode"]))))


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "render", "collect"))
    parser.add_argument("--scenes", nargs="*", choices=SCENES, default=list(SCENES))
    parser.add_argument("--copies", nargs="*", type=int, choices=TILES, default=[1, 2, 4])
    parser.add_argument("--skip-motion", action="store_true")
    args = parser.parse_args()
    modes = MODES[:2] if args.skip_motion else MODES
    if args.action == "collect":
        collect()
    elif args.action == "render":
        if sys.platform == "win32":
            raise SystemExit("Run render using the CG-Experiments WSL environment.")
        render(args.scenes, args.copies, modes)
    else:
        for name in args.scenes + [f"bicycle_dc_x{count}" for count in args.copies]:
            prepare(name, modes)


if __name__ == "__main__":
    cli()
