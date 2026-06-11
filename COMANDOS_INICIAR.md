# Comandos para iniciar

Use PowerShell ou Prompt de Comando. Se estiver dentro da pasta do projeto, rode os comandos com `python .\arquivo.py`.

Se os scripts estiverem copiados em `C:\Auto_Ia`, use os comandos completos abaixo.

## Juntar video + audio

Substitui o audio do video por um audio externo.

```powershell
python "C:\Auto_Ia\auto_ia_juntar_video_audio.py"
```

## Remover fundo por cor

Remove fundo preto, verde, azul, branco ou outra cor escolhida e exporta `.webm` com transparencia.

```powershell
python "C:\Auto_Ia\auto_ia_remove_fundo.py"
```

## Fade out com transparencia no final

Aplica fade out no final do video e tenta garantir transparencia total no trecho final.

```powershell
python "C:\Auto_Ia\auto_ia_fade_transparente.py"
```

## Somente os ultimos 0.20s transparentes

Nao remove fundo. Mantem o video normal e deixa apenas os ultimos `0.20s` 100% transparentes.

```powershell
python "C:\Auto_Ia\auto_ia_final_020_transparente.py"
```

## Fade final preservando o restante do video

Nao remove fundo. Aplica fade no alpha somente no trecho final e salva em `.webm`.

```powershell
python "C:\Auto_Ia\auto_ia_so_fade_final_transparente.py"
```

## Juntar 3 cenas + fade final transparente

Junta 3 videos em ordem e aplica transparencia no final do video final.

```powershell
python "C:\Auto_Ia\auto_ia_juntar_cenas_fade_final.py"
```

## Preto semitransparente embaixo + topo transparente

Feito para animacoes com fundo preto. Cria uma area preta semitransparente na parte de baixo e mantem o topo transparente.

```powershell
python "C:\Auto_Ia\auto_ia_preto_gradiente_60_40.py"
```

## Preto semitransparente + fade final

Combina o efeito de preto semitransparente na parte inferior com fade e transparencia no final.

```powershell
python "C:\Auto_Ia\auto_ia_preto_gradiente_fade_final.py"
```

## Dicas rapidas

- Voce pode arrastar o arquivo para o terminal quando o script pedir o caminho.
- Os arquivos finais sao salvos em `Downloads`.
- Para videos com transparencia, prefira saida `.webm`.
- Todos os scripts dependem de `ffmpeg` e `ffprobe` no PATH do Windows.
