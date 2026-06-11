#!/usr/bin/env python3
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

PRESETS = {
    "1": ("preto", "0x000000", 0.34, 0.12),
    "2": ("verde", "0x00FF00", 0.30, 0.10),
    "3": ("azul", "0x0000FF", 0.30, 0.10),
    "4": ("branco", "0xFFFFFF", 0.22, 0.10),
    "5": ("vermelho", "0xFF0000", 0.30, 0.10),
    "6": ("magenta", "0xFF00FF", 0.30, 0.10),
    "7": ("amarelo", "0xFFFF00", 0.30, 0.10),
    "8": ("ciano", "0x00FFFF", 0.30, 0.10),
}


def fail(msg: str, code: int = 1) -> None:
    print(f"\n[ERRO] {msg}")
    raise SystemExit(code)


def clean_path(raw: str) -> str:
    return raw.strip().strip('"').strip("'")


def as_float_rate(value: str) -> float:
    if not value:
        return 24.0
    try:
        return float(Fraction(value))
    except Exception:
        try:
            return float(value)
        except Exception:
            return 24.0


def fmt(n: float) -> str:
    return f"{n:.6f}".rstrip("0").rstrip(".")


def unique_output(downloads: Path, stem: str) -> Path:
    p = downloads / f"{stem}_sem_fundo.webm"
    if not p.exists():
        return p
    i = 1
    while True:
        candidate = downloads / f"{stem}_sem_fundo_{i}.webm"
        if not candidate.exists():
            return candidate
        i += 1


def ask_color():
    print("\nEscolha a cor do fundo:")
    print("1) Preto")
    print("2) Verde")
    print("3) Azul")
    print("4) Branco")
    print("5) Vermelho")
    print("6) Magenta")
    print("7) Amarelo")
    print("8) Ciano")
    print("9) Personalizado (HEX)")
    choice = input("Opcao: ").strip()

    if choice in PRESETS:
        return PRESETS[choice]

    if choice == "9":
        raw_hex = input("HEX (ex: 0x12AB34 ou #12AB34): ").strip().upper()
        v = raw_hex.replace("#", "")
        if v.startswith("0X"):
            v = v[2:]
        if len(v) != 6 or any(c not in "0123456789ABCDEF" for c in v):
            fail("HEX invalido.")
        color = f"0x{v}"

        sim = input("Similarity [0.30]: ").strip().replace(",", ".")
        blend = input("Blend [0.10]: ").strip().replace(",", ".")
        try:
            similarity = max(0.01, min(1.0, float(sim))) if sim else 0.30
            blend_v = max(0.0, min(1.0, float(blend))) if blend else 0.10
        except Exception:
            fail("Similarity/Blend invalidos.")
        return ("personalizado", color, similarity, blend_v)

    fail("Opcao invalida.")


def main() -> None:
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        fail("ffmpeg/ffprobe nao encontrados no PATH.")

    print("=== Auto IA: Remove Fundo por Cor ===")
    src_raw = input("Cole o caminho do video: ")
    src = Path(clean_path(src_raw))
    if not src.exists() or not src.is_file():
        fail("Arquivo de video nao encontrado.")

    color_name, color_hex, similarity, blend = ask_color()

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_streams",
            "-show_format",
            str(src),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if probe.returncode != 0:
        fail(f"Falha no ffprobe: {probe.stderr.strip()}")

    try:
        meta = json.loads(probe.stdout)
    except Exception:
        fail("Falha ao ler metadados do arquivo.")

    streams = meta.get("streams", [])
    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not video_stream:
        fail("Sem stream de video.")

    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    fps = as_float_rate(video_stream.get("avg_frame_rate") or video_stream.get("r_frame_rate") or "24")

    downloads = Path.home() / "Downloads"
    if not downloads.exists():
        downloads = src.parent
    out = unique_output(downloads, src.stem)

    use_fc = False
    if color_name == "verde":
        print("\nModo verde EXTREMO: ligado (anti-halo forte).")
        filter_complex = (
            "[0:v]"
            "chromakey=0x00FF00:0.26:0.12,"
            "chromakey=0x66CC66:0.18:0.08,"
            "colorkey=0x00FF00:0.18:0.06,"
            "format=yuva420p,split[kc][ka];"
            "[ka]alphaextract,erosion,erosion,gblur=sigma=0.8[am];"
            "[kc]format=rgba,"
            "despill=type=green:mix=1:expand=0.85:green=-10,"
            "despill=type=green:mix=0.9:expand=0.55:green=-6,"
            "colorchannelmixer=gg=0.93[dc];"
            "[dc][am]alphamerge,format=yuva420p,fps="
            + fmt(fps)
            + "[v]"
        )
        use_fc = True
    elif color_name == "azul":
        print("\nModo azul com limpeza de halo: ligado.")
        filter_complex = (
            "[0:v]"
            "chromakey=0x0000FF:0.26:0.12,"
            "chromakey=0x4A4AFF:0.18:0.08,"
            "colorkey=0x0000FF:0.18:0.06,"
            "format=yuva420p,split[kc][ka];"
            "[ka]alphaextract[am];"
            "[kc]format=rgba,despill=type=blue:mix=0.85:expand=0.35:blue=-0.25[dc];"
            "[dc][am]alphamerge,format=yuva420p,fps="
            + fmt(fps)
            + "[v]"
        )
        use_fc = True
    else:
        chain = ["format=rgba", f"colorkey={color_hex}:{fmt(similarity)}:{fmt(blend)}", "format=yuva420p"]
        chain.append(f"fps={fmt(fps)}")
        vf = ",".join(chain)

    cmd = ["ffmpeg", "-y", "-i", str(src)]
    if use_fc:
        cmd += ["-filter_complex", filter_complex, "-map", "[v]"]
    else:
        cmd += ["-vf", vf, "-map", "0:v:0"]

    cmd += [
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
    ]

    if has_audio:
        cmd += ["-map", "0:a:0", "-c:a", "libopus"]
    else:
        cmd += ["-an"]

    cmd.append(str(out))

    print(f"\nCor: {color_name} ({color_hex}) | similarity={similarity:.2f} blend={blend:.2f}")
    print("Processando...")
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
