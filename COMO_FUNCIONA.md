# Como funciona

Este projeto e um conjunto de automacoes em Python para preparar videos curtos com FFmpeg, principalmente para overlays de live, animacoes com transparencia e composicoes com audio.

Os scripts nao usam interface grafica. Cada um pergunta o caminho do arquivo no terminal, executa o FFmpeg e salva o resultado em `Downloads`.

## Dependencias

- Python 3 instalado.
- FFmpeg instalado.
- `ffmpeg` e `ffprobe` disponiveis no PATH do Windows.

Teste rapido:

```powershell
ffmpeg -version
ffprobe -version
python --version
```

## Scripts atuais

### auto_ia_juntar_video_audio.py

Junta um video com um audio externo.

Uso comum:
- colocar uma trilha ou SFX em um video pronto;
- manter o video como esta e trocar/adicionar o audio principal.

Saida:
- `.webm` com `opus` quando a entrada for `.webm`;
- `.mp4` com `aac` quando a entrada for outro formato.

### auto_ia_remove_fundo.py

Remove fundo por cor usando FFmpeg.

Opcoes:
- preto;
- verde;
- azul;
- branco;
- vermelho;
- magenta;
- amarelo;
- ciano;
- cor personalizada em HEX.

Saida:
- `.webm` com alpha/transparencia.

Observacao:
- fundos verdes com brilho ou borda podem exigir ajuste manual no comando FFmpeg. O script e uma base rapida para casos comuns.

### auto_ia_fade_transparente.py

Aplica fade out no final e tenta garantir que o trecho final fique transparente.

Uso comum:
- overlays que precisam desaparecer no final;
- videos curtos para live que nao podem deixar quadro visivel no ultimo frame.

Saida:
- `.webm` com alpha.

### auto_ia_final_020_transparente.py

Mantem o video inteiro normal e deixa somente os ultimos `0.20s` 100% transparentes.

Uso comum:
- quando o video tem fundo normal e voce nao quer remover nada;
- quando o objetivo e apenas evitar que o ultimo quadro fique visivel.

Importante:
- este script nao aplica chroma key;
- nao remove preto, verde ou qualquer outra cor;
- a alteracao e limitada ao final.

### auto_ia_so_fade_final_transparente.py

Aplica fade no trecho final e forca transparencia no fim.

Uso comum:
- quando voce quer um desaparecimento mais suave que o corte seco dos ultimos `0.20s`.

### auto_ia_juntar_cenas_fade_final.py

Junta 3 cenas em ordem e aplica transparencia no final do video final.

Uso comum:
- montar uma animacao final a partir de 3 videos separados;
- finalizar com sumico transparente para overlay.

### auto_ia_preto_gradiente_60_40.py

Cria uma faixa preta semitransparente na parte inferior do video e mantem a parte superior transparente.

Uso comum:
- animacoes 9:16 em live onde a parte inferior pode escurecer, mas a parte superior precisa mostrar a pessoa/camera.

### auto_ia_preto_gradiente_fade_final.py

Combina o preto semitransparente inferior com fade final e transparencia no fim.

Uso comum:
- versao completa para overlays que precisam de sombra inferior e sumico no final.

## Fluxo recomendado

1. Comece pelo video original.
2. Use `auto_ia_remove_fundo.py` apenas se realmente precisar remover uma cor.
3. Use `auto_ia_juntar_video_audio.py` quando precisar adicionar audio.
4. Use `auto_ia_final_020_transparente.py` ou `auto_ia_so_fade_final_transparente.py` para finalizar o ultimo trecho com transparencia.
5. Teste no TikTok LIVE Studio antes de entregar ao cliente.

## Observacoes para apresentacao futura

Este repositorio esta preparado para receber um video de demonstracao depois. Sugestao de roteiro:

1. Mostrar um video original.
2. Rodar um script pelo terminal.
3. Mostrar o arquivo salvo em `Downloads`.
4. Mostrar o resultado no TikTok LIVE Studio.
5. Explicar que o projeto automatiza tarefas repetitivas de FFmpeg.
