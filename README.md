# Auto IA Videos

Automacoes simples em Python + FFmpeg para preparar videos curtos, overlays de live, efeitos com transparencia e composicoes com audio.

O projeto nasceu para acelerar tarefas repetitivas que normalmente seriam feitas com comandos longos de FFmpeg: remover fundo por cor, adicionar audio, criar fade no final, garantir ultimo trecho transparente e montar cenas.

## Demo

Video de apresentacao em breve.

Quando o video estiver pronto, adicione aqui:

```md
[Assista a demonstracao](URL_DO_VIDEO)
```

## O que o projeto faz

- Junta video com audio externo.
- Remove fundo por cor e exporta com transparencia.
- Aplica fade out no final.
- Forca os ultimos `0.20s` do video a ficarem 100% transparentes.
- Junta 3 cenas e finaliza com transparencia.
- Cria faixa preta semitransparente na parte inferior para overlays de live.

## Requisitos

- Windows.
- Python 3.
- FFmpeg instalado.
- `ffmpeg` e `ffprobe` configurados no PATH.

Verifique no terminal:

```powershell
python --version
ffmpeg -version
ffprobe -version
```

## Como usar

Clone ou baixe este repositorio, abra o terminal na pasta do projeto e rode um dos scripts:

```powershell
python .\auto_ia_remove_fundo.py
```

Cada script pede o caminho do arquivo. Voce pode arrastar o video/audio para o terminal quando ele pedir o caminho.

Os arquivos finais sao salvos em `Downloads`.

## Scripts principais

### `auto_ia_juntar_video_audio.py`

Junta um video com um audio externo.

Use quando precisar colocar uma trilha, efeito sonoro ou audio final em um video ja pronto.

### `auto_ia_remove_fundo.py`

Remove fundo por cor e exporta `.webm` com alpha.

Cores disponiveis:

- preto;
- verde;
- azul;
- branco;
- vermelho;
- magenta;
- amarelo;
- ciano;
- HEX personalizado.

### `auto_ia_fade_transparente.py`

Aplica fade out no final e tenta garantir transparencia total no trecho final.

Use quando o video precisa desaparecer suavemente no fim.

### `auto_ia_final_020_transparente.py`

Mantem o video normal e deixa somente os ultimos `0.20s` 100% transparentes.

Use quando voce nao quer mexer no fundo, nas cores ou no restante do video.

### `auto_ia_so_fade_final_transparente.py`

Aplica fade no alpha apenas no final e exporta `.webm` com transparencia.

Use quando quiser fade suave sem remover fundo.

### `auto_ia_juntar_cenas_fade_final.py`

Junta 3 videos em ordem e aplica transparencia no final do video final.

Use para montar uma animacao a partir de cenas separadas.

### `auto_ia_preto_gradiente_60_40.py`

Cria uma faixa preta semitransparente na parte inferior e deixa a parte superior transparente.

Use para overlays 9:16 em live, quando a parte inferior pode escurecer sem tampar tudo.

### `auto_ia_preto_gradiente_fade_final.py`

Combina o efeito de faixa preta inferior com fade e transparencia no final.

## Comandos rapidos

Veja:

- [COMANDOS_INICIAR.md](COMANDOS_INICIAR.md)
- [COMO_FUNCIONA.md](COMO_FUNCIONA.md)

## Formatos de saida

- Use `.webm` quando precisar de transparencia.
- Use `.mp4` quando nao precisar de transparencia.
- Para overlays em live, prefira `.webm` com VP9 + alpha.

## Cuidados

- Remocao de fundo verde pode afetar partes do objeto se houver tons parecidos.
- Transparencia em video exige reencode, entao alguns processos podem demorar.
- Sempre teste o arquivo final no TikTok LIVE Studio antes de entregar.

## Roadmap

- Adicionar interface simples para escolher arquivos.
- Criar presets para TikTok LIVE Studio.
- Adicionar exemplos visuais antes/depois.
- Incluir video de demonstracao no README.
