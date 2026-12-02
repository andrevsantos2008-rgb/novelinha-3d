# Novelinha 3D

Pipeline em Python, usando o Blender, para gerar frames e episódios curtos (cerca de 1:30)
de uma novelinha com personagens que se movem de forma realista.

## Plano

1. **Base de render em Python** (feito nesta versão). Uma cena descrita em JSON vira frames PNG
   e depois um vídeo MP4.
2. **Personagens com esqueleto (rig).** Trocar os bonecos provisórios por personagens
   prontos (Mixamo, MakeHuman/MPFB) importados por script.
3. **Movimento real.** Webcam com MediaPipe → pose 3D → esqueleto do personagem; e IA de
   texto-para-movimento gerando animações aplicadas no mesmo esqueleto.
4. **Episódio piloto de 1:30.** Roteiro em arquivo de dados (cenas, câmeras, falas, ações),
   vozes por TTS com sincronia labial, render do episódio inteiro com um comando.

## Como rodar no Windows

1. Instale o Blender 5.x: `winget install BlenderFoundation.Blender`
   (ou baixe em blender.org).
2. Instale o ffmpeg: `winget install Gyan.FFmpeg`
3. Feche e abra o terminal (PowerShell) e confira: `blender --version` e `ffmpeg -version`.
   Se `blender` não for encontrado, use o caminho completo, por exemplo
   `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`.
4. Na pasta do projeto:

```powershell
# Prévia rápida (metade da resolução) e salva o .blend para você abrir e explorar
blender -b -P scripts/render_cena.py -- cenas/teste.json --previa --salvar-blend

# Junta os frames num vídeo
python scripts/montar_video.py saida/teste/frames saida/teste/teste.mp4 --fps 24
```

Abra `saida/teste/teste.blend` no Blender para ver a cena em 3D, girar a câmera e
apertar espaço para tocar a animação. É um bom jeito de aprender o Blender.

## Estrutura

```
cenas/            cenas em JSON (personagens, caminhos, câmera, render)
scripts/          render_cena.py (gera frames) e montar_video.py (frames → MP4)
src/novelinha/    cena.py (monta a cena) e render.py (motor, GPU, saída)
exemplos/         um frame e um vídeo de teste
```

## Formato da cena (`cenas/teste.json`)

- `duracao_s`, `fps`: duração e quadros por segundo.
- `personagens`: cada um com `nome`, cores, e `caminho` (lista de pontos x, y que ele
  percorre) ou `posicao` fixa. `camera_segue: true` faz a câmera acompanhar o personagem.
- `camera`: `posicao` (x, y, z) e `lente` em mm.
- `render.motor`: `EEVEE` (rápido, bom para prévias) ou `CYCLES` (realista, mais lento;
  usa a GPU se houver: `usar_gpu`, `amostras`).
