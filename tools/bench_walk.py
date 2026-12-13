"""Reproduce an uncapped, offscreen UE walk with the actual launcher preset."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.work'
GAME = ROOT / 'Unreal/Build/Windows/GDUTWalk.exe'
LAUNCHER = ROOT / '虚幻漫游.exe'


def preset_args(line):
    """Only forward numeric graphics settings from the local launcher export."""
    match = re.search(r' -ExecCmds="([^"]+)"$', line)
    if not match:
        raise ValueError('Missing settings in launcher export')
    settings = {}
    for pair in match[1].split(','):
        if not re.fullmatch(r'(?:sg\.|r\.|t\.)[A-Za-z0-9_.]+ -?\d+(?:\.\d+)?', pair):
            raise ValueError('Unexpected graphics command')
        key, value = pair.split()
        if key in settings:
            raise ValueError(f'Duplicate setting {key}')
        settings[key] = value
    if settings.get('r.VSync') != '0' or settings.get('t.MaxFPS') != '0':
        raise ValueError('Expected an uncapped launcher profile')
    return settings


def summary(values):
    ordered = sorted(values)
    def pct(p):
        return round(ordered[math.ceil(p * len(ordered)) - 1], 3)
    return {'mean': round(statistics.fmean(values), 3), 'p50': pct(.5),
            'p95': pct(.95), 'p99': pct(.99)}


def read_capture(path, frames, warmup):
    """Skip startup and the repeated header/footer. Never silently drop slow frames."""
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        headers = next(reader)
        data = []
        meta = {}
        for row in reader:
            if not row:
                continue
            # New GPU scopes can be appended during capture. UE repeats the
            # expanded header at EOF, earlier rows have no such scopes.
            if row[0] == headers[0] and 'FrameTime' in row:
                if row[:len(headers)] != headers:
                    raise ValueError('Unexpected column order in UE capture')
                headers = row
                continue
            if row[0] == '[HasHeaderRowAtEnd]':
                meta.update(zip(row[::2], row[1::2]))
                continue
            data.append(row)
    if not 0 <= warmup < frames or len(data) != frames:
        raise ValueError(f'Expected {frames} frames, got {len(data)}, warmup {warmup}')
    rows = data[warmup:]
    def series(key):
        idx = headers.index(key)
        values = [float(row[idx] or 0) if idx < len(row) else 0 for row in rows]
        if any(not math.isfinite(v) or v < 0 for v in values):
            raise ValueError(f'Invalid {key} timing')
        return values
    timings = {key: summary(series(key))
               for key in ('FrameTime', 'GPUTime', 'GameThreadTime', 'RenderThreadTime')}
    times = series('FrameTime')
    if min(times) <= 0 or timings['GPUTime']['mean'] <= 0:
        raise ValueError('No valid frame or GPU timing')
    costs = [(k[4:], statistics.fmean(series(k))) for k in headers if k.startswith('GPU/')]
    costs.sort(key=lambda item: -item[1])
    return {
        'gpu': meta['[gpu]'], 'driver': meta.get('[gpudriver]'), 'engine': meta.get('[engineversion]'),
        'resolution': [int(meta['[systemresolution.resx]']), int(meta['[systemresolution.resy]'])],
        'warmup': warmup, 'samples': len(times),
        'fps': round(1000 / statistics.fmean(times), 2),
        'over_33ms': sum(t > 1000 / 30 for t in times),
        'timings_ms': timings, 'gpu_scopes_ms': {k: round(v, 3) for k, v in costs[:12]},
    }


def check_client(log, settings):
    """Compare commands with effective console values and keep only player poses."""
    matches = re.findall(r'^\[[^\n]+?\]\[\s*\d+\]\s*((?:r|sg|t)\.[\w.]+) = "?(true|false|[-\d.]+)',
                         log, re.MULTILINE)
    values = {key: float({'true': 1, 'false': 0}.get(v, v)) for key, v in matches}
    for key, value in settings.items():
        if key not in values or not math.isclose(values[key], float(value), abs_tol=.0001):
            raise ValueError(f'Failed to confirm {key} from the UE log')
    poses = re.findall(r'FirstPersonCharacter_C_\d+\.CollisionCylinder\.RelativeLocation = '
                       r'\(X=([-\d.]+),Y=([-\d.]+),Z=([-\d.]+)\)', log)
    if len(poses) != 2:
        raise ValueError('Could not confirm both player positions')
    return [[float(v) for v in pose] for pose in poses]


def benchmark(args):
    if os.name != 'nt' or not (GAME.is_file() and LAUNCHER.is_file()):
        raise FileNotFoundError('Build the UE Windows Development client and launcher first')
    starts = json.loads((ROOT / 'Unreal/GDUTWalk/SourceArt/starts.json').read_bytes())
    if not 1 <= args.spot <= len(starts):
        raise ValueError(f'Choose a starting point from 1 to {len(starts)}')
    if not 0 <= args.warmup <= 10000 or not 60 <= args.frames - args.warmup <= 10000:
        raise ValueError('Measure 60–10000 frames after a nonnegative warmup')
    WORK.mkdir(exist_ok=True)
    subprocess.run([str(LAUNCHER), '--render-menu', str(ROOT)], cwd=ROOT, check=True)
    profile = json.loads((WORK / 'profiles.json').read_bytes())[args.preset]
    settings = preset_args(profile['arguments'])
    w, h = (int(re.search(rf'-Res{axis}=(\d+)', profile['arguments'])[1]) for axis in 'XY')
    cfg = ','.join(f'{k} {v}' for k, v in settings.items())
    if not args.stationary:
        cfg += ',Input.+key W 1'
    cfg += f',csvprofile exitoncompletion,csvprofile frames={args.frames}'
    folder = Path(tempfile.mkdtemp(dir=WORK, prefix='ue-bench-'))
    tag = 'Gate' if args.spot == 1 else f'Spot{args.spot:02d}'
    level = 'Campus' + ('' if args.phase == 'Day' else args.phase)
    # UE expects quotes around the value of -ExecCmds, not the entire switch.
    # The fixed simulation step does not cap wall-clock rendering. CSV FrameTime
    # measures elapsed wall time independently of the update interval.
    step = '-Deterministic -fps=60 ' if args.matched else ''
    anchors = [max(args.warmup, 2), args.frames - 4]
    track = ','.join(f'{frame}:getall CapsuleComponent RelativeLocation' for frame in anchors)
    command = (f'"{GAME}" /Game/GDUT/{level}#{tag} -RenderOffscreen -windowed '
               f'-DefaultViewportMouseCaptureMode=NoCapture '
               f'-ini:Input:[/Script/Engine.InputSettings]:bCaptureMouseOnLaunch=False '
               f'-ResX={w} -ResY={h} -NoSplash -NoP4 -NoLiveCoding -NoSound -NoAnalytics '
               f'-NoScreenMessages -unattended -UserDir="{folder / "Local"}" '
               f'-abslog="{folder / "client.log"}" -seconds={120 + args.frames // 4} '
               f'{step}-csvGpuStats -csvExecCmds="{track}" -ExecCmds="{cfg}"')
    env = os.environ.copy()
    for var, name in [('TEMP', 'Temp'), ('TMP', 'Temp'), ('CUDA_CACHE_PATH', 'CUDA')]:
        cache = ROOT / 'Unreal/cache' / name
        cache.mkdir(parents=True, exist_ok=True)
        env[var] = str(cache)
    print('Profiling in', folder, flush=True)
    subprocess.run(command, cwd=GAME.parent, env=env, check=True)
    captures = list((folder / 'Local').rglob('*.csv'))
    if len(captures) != 1:
        raise RuntimeError(f'Expected one CSV in {folder}')
    result = read_capture(captures[0], args.frames, args.warmup)
    if result['resolution'] != [w, h]:
        raise RuntimeError('Actual output resolution did not match the requested size')
    log = (folder / 'client.log').read_text('utf-8', errors='replace')
    poses = check_client(log, settings)
    result.update(position_frames=anchors, positions_cm=poses,
                  preset=profile['name'], settings=settings, spot=list(starts)[args.spot - 1],
                  phase=args.phase, moving=not args.stationary, fixed_step_hz=60 if args.matched else None,
                  offscreen=True)
    output = folder / 'timings.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    print(f"{w}×{h} @ {settings['r.ScreenPercentage']}% | {result['fps']} fps | "
          f"GPU p95 {result['timings_ms']['GPUTime']['p95']} ms | {output}")


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--preset', type=int, choices=range(5), default=3)
    cli.add_argument('--spot', type=int, default=12)
    cli.add_argument('--phase', choices=['Day', 'Evening', 'Night'], default='Day')
    cli.add_argument('--frames', type=int, default=600)
    cli.add_argument('--warmup', type=int, default=120)
    cli.add_argument('--stationary', action='store_true')
    cli.add_argument('--matched', action='store_true',
                     help='Use a fixed 1/60 s simulation step for matching paths')
    benchmark(cli.parse_args())
