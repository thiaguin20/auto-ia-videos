#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path


def fail(msg: str, code: int = 1) -> None:
    print(f"\n[ERRO] {msg}")
    raise SystemExit(code)


def clean_path(raw: str) -> str:
    return raw.strip().strip('"').strip("'")


def unique_output(downloads: Path, stem: str, ext: str) -> Path:
    p = downloads / f"{stem}_com_som{ext}"
    if not p.exists():
        return p
    i = 1
    while True:
        c = downloads / f"{stem}_com_som_{i}{ext}"
        if not c.exists():
            return c
        i += 1


def main() -> None:
    print("=== Auto IA: Juntar Video + Audio ===")
    video_raw = input("Caminho do video: ")
    audio_raw = input("Caminho do audio: ")

    video = Path(clean_path(video_raw))
    audio = Path(clean_path(audio_raw))

    if not video.exists() or not video.is_file():
        fail("Video nao encontrado.")
    if not audio.exists() or not audio.is_file():
        fail("Audio nao encontrado.")

    downloads = Path.home() / "Downloads"
    if not downloads.exists():
        downloads = video.parent

    in_ext = video.suffix.lower()
    if in_ext == ".webm":
        out_ext = ".webm"
        out = unique_output(downloads, video.stem, out_ext)
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video),
            "-i",
            str(audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "libopus",
            "-shortest",
            str(out),
        ]
    else:
        out_ext = ".mp4"
        out = unique_output(downloads, video.stem, out_ext)
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video),
            "-i",
            str(audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out),
        ]

    print("\nProcessando...")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        fail("Erro no ffmpeg. Veja o log acima.", result.returncode)

    print("\nConcluido com sucesso.")
    print(f"Arquivo salvo em Downloads: {out}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelado.")
