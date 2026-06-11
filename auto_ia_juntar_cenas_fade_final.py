import subprocess
import sys
from pathlib import Path

DOWNLOADS = Path.home() / "Downloads"


def run(cmd):
    print("\nExecutando:")
    print(" ".join(f'"{c}"' if " " in c else c for c in cmd))
    subprocess.run(cmd, check=True)


def ffprobe_value(path, entry):
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        entry,
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    return subprocess.check_output(cmd, text=True, encoding="utf-8", errors="ignore").strip()


def ask_video(index):
    while True:
        raw = input(f"Arraste/cole o caminho do video {index} e aperte Enter: ").strip().strip('"')
        path = Path(raw)
        if path.exists() and path.is_file():
            return path
        print("Arquivo nao encontrado. Tente novamente.")


def main():
    print("Auto IA - juntar 3 cenas + fade final transparente")
    print("Nao remove fundo e nao altera o video antes do final.")
    print("Saida sera salva em Downloads como .webm com alpha.\n")

    videos = [ask_video(i) for i in range(1, 4)]

    fade_raw = input("Duracao do fade final em segundos [0.40]: ").strip().replace(",", ".")
    fade = float(fade_raw) if fade_raw else 0.40
    if fade <= 0:
        print("Fade precisa ser maior que zero.")
        sys.exit(1)

    hard_raw = input("Quanto antes do fim zerar 100% transparente, em segundos [0.06]: ").strip().replace(",", ".")
    hard_gap = float(hard_raw) if hard_raw else 0.06
    if hard_gap < 0:
        hard_gap = 0.0

    temp_dir = DOWNLOADS / "auto_ia_temp_concat"
    temp_dir.mkdir(exist_ok=True)
    normalized = []

    print("\nNormalizando cenas para evitar erro de concatenacao...")
    for idx, video in enumerate(videos, start=1):
        out = temp_dir / f"cena_{idx:02d}.mp4"
        normalized.append(out)
        run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(video),
                "-vf",
                "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:black,fps=24,format=yuv420p",
                "-map",
                "0:v:0",
                "-map",
                "0:a?",
                "-c:v",
                "libx264",
                "-preset",
                "ultrafast",
                "-crf",
                "18",
                "-c:a",
                "aac",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-shortest",
                str(out),
            ]
        )

    concat_list = temp_dir / "lista.txt"
    concat_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in normalized), encoding="utf-8")

    joined_mp4 = temp_dir / "cenas_juntas.mp4"
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(joined_mp4),
        ]
    )

    duration = float(ffprobe_value(joined_mp4, "format=duration"))
    fade_start = max(duration - fade, 0.0)
    hard_time = max(duration - hard_gap, 0.0)

    out = DOWNLOADS / "cenas_juntas_fade_final_transparente.webm"
    filter_complex = (
        f"[0:v]format=rgba,split[color][alpha_src];"
        f"[alpha_src]alphaextract,"
        f"fade=t=out:st={fade_start:.3f}:d={fade:.3f},"
        f"geq=lum='if(gte(T,{hard_time:.3f}),0,lum(X,Y))'[a];"
        f"[color][a]alphamerge,format=yuva420p[v]"
    )

    print("\nAplicando fade somente no final e zerando alpha nos ultimos frames...")
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(joined_mp4),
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
    print("O video fica normal ate o final; o fade mexe apenas no trecho final.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(f"\nErro ao executar FFmpeg. Codigo: {exc.returncode}")
        sys.exit(exc.returncode)
