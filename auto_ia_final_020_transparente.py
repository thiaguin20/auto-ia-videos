import subprocess
import sys
from pathlib import Path

DOWNLOADS = Path.home() / "Downloads"


def run(cmd):
    print("\nExecutando:")
    print(" ".join(f'"{part}"' if " " in part else part for part in cmd))
    subprocess.run(cmd, check=True)


def duration_seconds(video):
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "csv=p=0",
        str(video),
    ]
    return float(subprocess.check_output(cmd, text=True).strip())


def ask_video():
    while True:
        raw = input("Arraste/cole o caminho do video e aperte Enter: ").strip().strip('"')
        video = Path(raw)
        if video.exists() and video.is_file():
            return video
        print("Arquivo nao encontrado. Tente novamente.")


def main():
    print("Auto IA - deixar somente os ultimos 0.20s transparentes")
    print("Nao remove fundo, nao faz chroma key e nao altera o restante do video.\n")

    video = ask_video()
    duration = duration_seconds(video)
    start = max(duration - 0.20, 0)
    output = DOWNLOADS / f"{video.stem}_final_020_transparente.webm"

    filter_complex = (
        f"[0:v]format=rgba,split[color][alpha_src];"
        f"[alpha_src]alphaextract,"
        f"geq=lum='if(gte(T,{start:.3f}),0,lum(X,Y))'[a];"
        f"[color][a]alphamerge,format=yuva420p[v]"
    )

    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video),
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
            str(output),
        ]
    )

    print("\nFinalizado.")
    print(f"Arquivo salvo em: {output}")
    print("Somente os ultimos 0.20s foram forcados para 100% transparente.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(f"\nErro ao executar FFmpeg. Codigo: {exc.returncode}")
        sys.exit(exc.returncode)
