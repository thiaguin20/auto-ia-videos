import subprocess
import sys
from pathlib import Path

DOWNLOADS = Path.home() / "Downloads"


def run(cmd):
    print("\nExecutando:")
    print(" ".join(f'"{part}"' if " " in part else part for part in cmd))
    subprocess.run(cmd, check=True)


def ffprobe_duration(path):
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    return float(subprocess.check_output(cmd, text=True).strip())


def ask_video():
    while True:
        raw = input("Arraste/cole o caminho do video e aperte Enter: ").strip().strip('"')
        path = Path(raw)
        if path.exists() and path.is_file():
            return path
        print("Arquivo nao encontrado. Tente novamente.")


def main():
    print("Auto IA - somente fade out final + final 100% transparente")
    print("Nao remove fundo e nao altera o video antes do trecho final.\n")

    video = ask_video()

    fade_raw = input("Duracao do fade final em segundos [0.40]: ").strip().replace(",", ".")
    fade = float(fade_raw) if fade_raw else 0.40
    if fade <= 0:
        print("Fade precisa ser maior que zero.")
        sys.exit(1)

    hard_raw = input("Zerar totalmente quantos segundos antes do fim [0.25]: ").strip().replace(",", ".")
    hard_gap = float(hard_raw) if hard_raw else 0.25
    if hard_gap < 0:
        hard_gap = 0.0

    duration = ffprobe_duration(video)
    fade_start = max(duration - fade, 0.0)
    hard_time = max(duration - hard_gap, 0.0)

    out = DOWNLOADS / f"{video.stem}_fade_final_100_transparente.webm"

    # Preserva o alpha original antes do final; o fade mexe somente na mascara alpha.
    filter_complex = (
        f"[0:v]format=rgba,split[color][alpha_src];"
        f"[alpha_src]alphaextract,"
        f"fade=t=out:st={fade_start:.3f}:d={fade:.3f},"
        f"geq=lum='if(gte(T,{hard_time:.3f}),0,lum(X,Y))'[a];"
        f"[color][a]alphamerge,format=yuva420p[v]"
    )

    input_args = ["-i", str(video)]
    if video.suffix.lower() == ".webm":
        input_args = ["-c:v", "libvpx-vp9", "-i", str(video)]

    run(
        [
            "ffmpeg",
            "-y",
            *input_args,
            "-filter_complex",
            filter_complex,
            "-map",
            "[v]",
            "-map",
            "0:a?",
            "-c:v",
            "libvpx-vp9",
            "-pix_fmt",
            "yuva420p",
            "-auto-alt-ref",
            "0",
            "-b:v",
            "0",
            "-crf",
            "24",
            "-c:a",
            "libopus",
            "-shortest",
            str(out),
        ]
    )

    print("\nFinalizado.")
    print(f"Arquivo salvo em: {out}")
    print("O video so recebe fade no final; os ultimos frames ficam 100% transparentes.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(f"\nErro ao executar FFmpeg. Codigo: {exc.returncode}")
        sys.exit(exc.returncode)
