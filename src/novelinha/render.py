"""Configura o motor de render e gera os frames em PNG."""
import os

import bpy


def configurar(cena, config):
    r = config.get("render", {})
    motor = r.get("motor", "EEVEE").upper()
    if motor == "CYCLES":
        cena.render.engine = "CYCLES"
        cena.cycles.samples = r.get("amostras", 64)
        cena.cycles.device = "GPU" if r.get("usar_gpu", True) else "CPU"
        if cena.cycles.device == "GPU":
            _ativar_gpu()
    else:
        cena.render.engine = "BLENDER_EEVEE"
    cena.render.resolution_x, cena.render.resolution_y = r.get("resolucao", (1280, 720))
    cena.render.resolution_percentage = r.get("escala_pct", 100)
    cena.render.image_settings.file_format = "PNG"


def _ativar_gpu():
    """Tenta ligar a GPU no Cycles (OptiX/CUDA para NVIDIA, HIP para AMD).
    Se não houver GPU compatível, o Blender cai para a CPU."""
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return
    for tipo in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = tipo
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == tipo for d in prefs.devices):
            for d in prefs.devices:
                d.use = True
            print(f"[render] GPU ativada via {tipo}")
            return
    print("[render] Nenhuma GPU compatível encontrada, usando CPU")
    bpy.context.scene.cycles.device = "CPU"


def gerar_frames(cena, pasta_saida):
    os.makedirs(pasta_saida, exist_ok=True)
    cena.render.filepath = os.path.join(os.path.abspath(pasta_saida), "frame_")
    bpy.ops.render.render(animation=True)
    print(f"[render] Frames salvos em {pasta_saida}")
