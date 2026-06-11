#!/usr/bin/env python3
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

FADE_SECONDS = 0.23
TAIL_TRANSPARENT_SECONDS = 0.06
VIDEO_CRF = 30


def q(s: str) -> str:
    return s.strip().strip('"').strip("'")


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def fail(msg: str, code: int = 1):
    print(f"\n[ERRO] {msg}")
    sys.exit(code)


def pick_output(downloads: Path, stem: str) -> Path:
    base = downloads / f"{stem}_auto_fade_transparente.webm"
    if not base.exists():
        return base
    i = 1
    while True:
        candidate = downloads / f"{stem}_auto_fade_transparente_{i}.webm"
        if not candidate.exists():
            return candidate
        i += 1


def to_float_rate(value: str) -> float:
    if not value:
        return 24.0
    try:
        return float(Fraction(value))
    except Exception:
        try:
            return float(value)
        except Exception:
            return 24.0


def fmt(num: float) -> str:
    return f"{num:.6f}".rstrip("0").rstrip(".")


def main():
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        fail("ffmpeg/ffprobe nao encontrados no PATH.")

    print("=== Auto IA: Fade + Transparencia no Final ===")
    print("(Sem remover preto/verde. So mexe no final.)")
    print("Cole o caminho do video e pressione Enter.")
    raw = input("Video: ").strip()
    video_path = Path(q(raw))

    if not video_path.exists() or not video_path.is_file():
        fail("Arquivo de video nao encontrado.")

    probe = run([
        "ffprobe", "-v", "error",
        "-print_format", "json",
        "-show_streams",
        "-show_format",
        str(video_path),
    ])
    if probe.returncode != 0:
        fail(f"Falha no ffprobe: {probe.stderr.strip()}")

    try:
        meta = json.loads(probe.stdout)
    except Exception:
        fail("Nao foi possivel ler metadados do video.")

    streams = meta.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not vstream:
        fail("Nao encontrei stream de video.")

    has_audio = any(s.get("codec_type") == "audio" for s in streams)

    width = int(vstream.get("width") or 720)
    height = int(vstream.get("height") or 1280)
    fps = to_float_rate(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate") or "24")

    duration = None
    try:
        duration = float(meta.get("format", {}).get("duration"))
    except Exception:
        pass
    if not duration:
        try:
            duration = float(vstream.get("duration"))
        except Exception:
            duration = 0.0
    if duration <= 0:
        fail("Duracao invalida para processar.")

    tail = min(TAIL_TRANSPARENT_SECONDS, max(duration * 0.2, 0.01))
    fade = min(FADE_SECONDS, max(duration - tail - 0.01, 0.05))
    fade_start = max(duration - (fade + tail), 0.0)
    main_trim_end = max(duration - tail, 0.0)

    downloads = Path.home() / "Downloads"
    if not downloads.exists():
        downloads = video_path.parent

    out_path = pick_output(downloads, video_path.stem)

    vf = (
        f"[0:v]format=yuva420p,"
        f"fade=t=out:st={fmt(fade_start)}:d={fmt(fade)}:alpha=1,"
        f"trim=0:{fmt(main_trim_end)},setpts=PTS-STARTPTS[vf];"
        f"color=c=black@0.0:s={width}x{height}:r={fmt(fps)}:d={fmt(tail)},"
        f"format=yuva420p[vt];"
        f"[vf][vt]concat=n=2:v=1:a=0[v]"
    )

    if has_audio:
        af = (
            f";[0:a]afade=t=out:st={fmt(fade_start)}:d={fmt(fade)},"
            f"atrim=0:{fmt(duration)},asetpts=PTS-STARTPTS[a]"
        )
        filter_complex = vf + af
    else:
        filter_complex = vf

    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-filter_complex", filter_complex,
        "-map", "[v]",
    ]
    if has_audio:
        cmd += ["-map", "[a]", "-c:a", "libopus"]

    cmd += [
        "-c:v", "libvpx-vp9",
        "-pix_fmt", "yuva420p",
        "-b:v", "0",
        "-crf", str(VIDEO_CRF),
        str(out_path),
    ]

    print("\nProcessando... isso pode demorar um pouco.")
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        fail("ffmpeg retornou erro. Verifique o log acima.", proc.returncode)

    print("\nConcluido com sucesso.")
    print(f"Arquivo salvo em Downloads: {out_path}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelado pelo usuario.")
