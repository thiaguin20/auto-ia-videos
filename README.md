# Auto IA Videos

Automação em Python para preparar vídeos curtos, overlays de live, composições com áudio, fades e exportações com transparência usando FFmpeg.

## Demonstração

<video src="assets/demo.mp4" controls muted></video>

Se o vídeo não aparecer no GitHub, acesse diretamente: [assets/demo.mp4](assets/demo.mp4).

## O que o projeto faz

- Junta vídeo com áudio externo.
- Remove fundo por cor e exporta com transparência.
- Aplica fade out no final do vídeo.
- Força os últimos `0.20s` do vídeo a ficarem transparentes.
- Junta cenas em sequência e finaliza com transparência.
- Cria faixa preta semitransparente para overlays de live.

## Tecnologias

- Python
- FFmpeg
- ffprobe
- Manipulação de vídeo
- Automação por scripts

## Scripts principais

- `auto_ia_juntar_video_audio.py`: combina vídeo e áudio externo.
- `auto_ia_remove_fundo.py`: remove fundo por cor e gera `.webm` com alpha.
- `auto_ia_fade_transparente.py`: aplica fade final com transparência.
- `auto_ia_final_020_transparente.py`: deixa apenas o final transparente.
- `auto_ia_juntar_cenas_fade_final.py`: une três cenas e aplica fade final.
- `auto_ia_preto_gradiente_60_40.py`: cria overlay inferior escuro e semitransparente.

## Como rodar

Pré-requisitos:

- Windows
- Python 3
- FFmpeg e ffprobe no PATH

```powershell
python --version
ffmpeg -version
ffprobe -version
```

Execute um script:

```powershell
python .\auto_ia_remove_fundo.py
```

Os scripts pedem os caminhos dos arquivos no terminal. É possível arrastar o vídeo ou áudio para o terminal quando o caminho for solicitado.

## Status

Projeto funcional, criado para acelerar tarefas repetitivas de edição e preparação de vídeos.
