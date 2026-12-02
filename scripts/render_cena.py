"""Renderiza uma cena descrita em JSON.

Com o Blender instalado (recomendado no Windows):
    blender -b -P scripts/render_cena.py -- cenas/teste.json

Ou com o módulo bpy (pip install bpy, exige a versão de Python certa):
    python scripts/render_cena.py cenas/teste.json

Opções depois do JSON:
    --saida PASTA     pasta dos frames (padrão: saida/<nome da cena>)
    --previa          render rápido em 50% da resolução
    --salvar-blend    também salva o .blend para abrir no Blender e explorar
"""
import argparse
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from novelinha import cena as cena_mod  # noqa: E402
from novelinha import render  # noqa: E402


def argumentos():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("config")
    p.add_argument("--saida")
    p.add_argument("--previa", action="store_true")
    p.add_argument("--salvar-blend", action="store_true")
    return p.parse_args(argv)


def main():
    args = argumentos()
    with open(args.config, encoding="utf-8") as f:
        config = json.load(f)
    nome = os.path.splitext(os.path.basename(args.config))[0]
    saida = args.saida or os.path.join(RAIZ, "saida", nome)

    cena = cena_mod.montar(config)
    render.configurar(cena, config)
    if args.previa:
        cena.render.resolution_percentage = 50
    if args.salvar_blend:
        import bpy
        os.makedirs(saida, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(saida), f"{nome}.blend"))
    render.gerar_frames(cena, os.path.join(saida, "frames"))


if __name__ == "__main__":
    main()
