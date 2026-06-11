#!/usr/bin/env python3
import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path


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


def ask_float(prompt: str, default: float, min_v: float, max_v: float) -> float:
    raw = input(prompt).strip().replace(",", ".")
    if not raw:
        return default
    try:
        v = float(raw)
    except Exception:
        fail(f"Valor invalido para: {prompt}")
    return max(min_v, min(max_v, v))


def unique_output(downloads: Path, stem: str) -> Path:
    out = downloads / f"{stem}_preto_gradiente_fade_final.webm"
    if not out.exists():
        return out
    i = 1
    while True:
        c = downloads / f"{stem}_preto_gradiente_fade_final_{i}.webm"
        if not c.exists():
            return c
        i += 1


def main() -> None:
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        fail("ffmpeg/ffprobe nao encontrados no PATH.")

    print("=== Auto IA: Preto Gradiente + Fade + Final Transparente ===")
    print("Cole o caminho do video e pressione Enter.")
    src_raw = input("Video: ")
    src = Path(clean_path(src_raw))
    if not src.exists() or not src.is_file():
        fail("Arquivo de video nao encontrado.")

    print("\nAjustes (Enter = padrao):")
    coverage_pct = ask_float("Cobertura inferior (%) [60]: ", 60.0, 1.0, 100.0)
    opacity_pct = ask_float("Opacidade da faixa preta (%) [90]: ", 90.0, 0.0, 100.0)
    edge_pct = ask_float("Espessura da transicao na linha (%) [2.0]: ", 2.0, 0.1, 20.0)
    edge_blur_px = ask_float("Desfoque da borda (px) [2.2]: ", 2.2, 0.0, 20.0)
    edge_wave_px = ask_float("Ondulacao da borda (px) [10]: ", 10.0, 0.0, 80.0)
    edge_wave_period_px = ask_float("Largura da ondulacao (px) [260]: ", 260.0, 40.0, 2000.0)
    similarity = ask_float("Recorte do preto (similarity) [0.34]: ", 0.34, 0.01, 1.0)
    blend = ask_float("Recorte do preto (blend) [0.12]: ", 0.12, 0.0, 1.0)
    fade_sec = ask_float("Duracao do fade final (s) [0.23]: ", 0.23, 0.05, 5.0)
    tail_sec = ask_float("Cauda 100% transparente no fim (s) [0.06]: ", 0.06, 0.01, 2.0)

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
        fail("Falha ao ler metadados do video.")

    streams = meta.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not vstream:
        fail("Nao encontrei stream de video.")
    has_audio = any(s.get("codec_type") == "audio" for s in streams)

    width = int(vstream.get("width") or 720)
    height = int(vstream.get("height") or 1280)
    fps = as_float_rate(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate") or "24")

    try:
        duration = float(meta.get("format", {}).get("duration", 0))
    except Exception:
        duration = 0.0
    if duration <= 0:
        try:
            duration = float(vstream.get("duration", 0))
        except Exception:
            duration = 0.0
    if duration <= 0:
        fail("Duracao invalida para processar.")

    tail = min(tail_sec, max(duration * 0.30, 0.01))
    fade = min(fade_sec, max(duration - tail - 0.01, 0.05))
    fade_start = max(duration - (fade + tail), 0.0)
    main_end = max(duration - tail, 0.0)

    y_top = max(0.0, height * (1.0 - (coverage_pct / 100.0)))
    alpha_max = max(0.0, min(255.0, 255.0 * (opacity_pct / 100.0)))
    edge_px = max(1.0, height * (edge_pct / 100.0))
    y_edge = min(float(height), y_top + edge_px)
    wave_amp = edge_wave_px
    wave_period = edge_wave_period_px

    downloads = Path.home() / "Downloads"
    if not downloads.exists():
        downloads = src.parent
    out = unique_output(downloads, src.stem)

    filter_complex = (
        f"[0:v]colorkey=0x000000:{fmt(similarity)}:{fmt(blend)},format=yuva420p[fg];"
        f"color=c=black@0.0:s={width}x{height}:r={fmt(fps)}:d={fmt(duration)},format=rgba,"
        f"geq=r='0':g='0':b='0':a='if(lte(Y,{fmt(y_top)}+{fmt(wave_amp)}*sin(2*PI*X/{fmt(wave_period)})+{fmt(wave_amp*0.5)}*sin(2*PI*X/{fmt(wave_period*0.53)})),0,if(gte(Y,{fmt(y_edge)}+{fmt(wave_amp)}*sin(2*PI*X/{fmt(wave_period)})+{fmt(wave_amp*0.5)}*sin(2*PI*X/{fmt(wave_period*0.53)})),{fmt(alpha_max)},{fmt(alpha_max)}*(Y-({fmt(y_top)}+{fmt(wave_amp)}*sin(2*PI*X/{fmt(wave_period)})+{fmt(wave_amp*0.5)}*sin(2*PI*X/{fmt(wave_period*0.53)})))/(({fmt(y_edge)}+{fmt(wave_amp)}*sin(2*PI*X/{fmt(wave_period)})+{fmt(wave_amp*0.5)}*sin(2*PI*X/{fmt(wave_period*0.53)}))-({fmt(y_top)}+{fmt(wave_amp)}*sin(2*PI*X/{fmt(wave_period)})+{fmt(wave_amp*0.5)}*sin(2*PI*X/{fmt(wave_period*0.53)})))))'[bg0];"
        f"[bg0]gblur=sigma={fmt(edge_blur_px)}[bg];"
        f"[bg][fg]overlay=format=auto[base];"
        f"[base]fade=t=out:st={fmt(fade_start)}:d={fmt(fade)}:alpha=1,trim=0:{fmt(main_end)},setpts=PTS-STARTPTS[vf];"
        f"color=c=black@0.0:s={width}x{height}:r={fmt(fps)}:d={fmt(tail)},format=yuva420p[vt];"
        f"[vf][vt]concat=n=2:v=1:a=0[v]"
    )
    if has_audio:
        filter_complex += (
            f";[0:a]afade=t=out:st={fmt(fade_start)}:d={fmt(fade)},"
            f"atrim=0:{fmt(duration)},asetpts=PTS-STARTPTS[a]"
        )

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src),
        "-filter_complex",
        filter_complex,
        "-map",
        "[v]",
    ]
    if has_audio:
        cmd += ["-map", "[a]", "-c:a", "libopus"]
    else:
        cmd += ["-an"]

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
