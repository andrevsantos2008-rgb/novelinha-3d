"""Monta uma cena a partir de um dicionário de configuração (lido de um JSON).

Tudo aqui é bpy puro, então roda tanto dentro do Blender
(blender -b -P ...) quanto com o módulo `pip install bpy`.
"""
import math

import bpy
from mathutils import Vector


def limpar_cena():
    """Apaga tudo da cena padrão (cubo, luz, câmera) e os dados órfãos."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(nome, cor, rugosidade=0.6):
    """Material simples (Principled BSDF) com cor RGB de 0 a 1."""
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*cor, 1.0)
    bsdf.inputs["Roughness"].default_value = rugosidade
    return mat


def criar_chao(tamanho, cor):
    bpy.ops.mesh.primitive_plane_add(size=tamanho, location=(0, 0, 0))
    chao = bpy.context.active_object
    chao.name = "Chao"
    chao.data.materials.append(material("MatChao", cor, 0.9))
    return chao


def criar_personagem(nome, cor_corpo, cor_cabeca, altura=1.7):
    """Personagem provisório estilizado: corpo em cápsula + cabeça esférica.

    Na etapa 2 ele é trocado por um personagem com esqueleto (rig).
    O objeto raiz é um Empty: é ele que se move pela cena.
    """
    raiz = bpy.data.objects.new(nome, None)
    bpy.context.collection.objects.link(raiz)

    raio_corpo = altura * 0.15
    alt_corpo = altura * 0.62
    bpy.ops.mesh.primitive_cylinder_add(radius=raio_corpo, depth=alt_corpo,
                                        location=(0, 0, alt_corpo / 2 + 0.05))
    corpo = bpy.context.active_object
    corpo.name = f"{nome}_Corpo"
    mod = corpo.modifiers.new("Bevel", "BEVEL")
    mod.width = raio_corpo * 0.9
    mod.segments = 8
    bpy.ops.object.shade_smooth()
    corpo.data.materials.append(material(f"Mat{nome}Corpo", cor_corpo))
    corpo.parent = raiz

    raio_cabeca = altura * 0.12
    bpy.ops.mesh.primitive_uv_sphere_add(radius=raio_cabeca,
                                         location=(0, 0, alt_corpo + raio_cabeca + 0.1))
    cabeca = bpy.context.active_object
    cabeca.name = f"{nome}_Cabeca"
    bpy.ops.object.shade_smooth()
    cabeca.data.materials.append(material(f"Mat{nome}Cabeca", cor_cabeca, 0.4))
    cabeca.parent = raiz
    return raiz


def animar_caminho(obj, pontos, frame_inicio, frame_fim):
    """Move `obj` pelos pontos (x, y) com keyframes distribuídos por distância,
    virando o personagem para a direção do movimento."""
    pts = [Vector((x, y, 0.0)) for x, y in pontos]
    distancias = [0.0]
    for a, b in zip(pts, pts[1:]):
        distancias.append(distancias[-1] + (b - a).length)
    total = distancias[-1] or 1.0
    for i, (p, d) in enumerate(zip(pts, distancias)):
        frame = frame_inicio + (frame_fim - frame_inicio) * d / total
        obj.location = p
        alvo = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        obj.rotation_euler = (0, 0, math.atan2(alvo.y, alvo.x) - math.pi / 2)
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)


def criar_luzes():
    """Iluminação de três pontos: principal, preenchimento e contraluz."""
    luzes = [("Principal", (4, -4, 6), 350), ("Preenchimento", (-5, -3, 4), 120),
             ("Contraluz", (0, 6, 5), 250)]
    for nome, pos, potencia in luzes:
        dados = bpy.data.lights.new(nome, "AREA")
        dados.energy = potencia
        dados.size = 3
        luz = bpy.data.objects.new(nome, dados)
        luz.location = pos
        bpy.context.collection.objects.link(luz)
        rastrear(luz, Vector((0, 0, 1)))
    mundo = bpy.data.worlds.new("Mundo")
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.7, 0.9, 1)
    mundo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    bpy.context.scene.world = mundo


def rastrear(obj, alvo):
    """Aponta o eixo -Z do objeto (câmeras e luzes) para `alvo`."""
    direcao = alvo - Vector(obj.location)
    obj.rotation_euler = direcao.to_track_quat("-Z", "Y").to_euler()


def criar_camera(posicao, seguir=None, lente=35):
    dados = bpy.data.cameras.new("Camera")
    dados.lens = lente
    cam = bpy.data.objects.new("Camera", dados)
    cam.location = posicao
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    if seguir is not None:
        # Mira um ponto na altura do peito, não nos pés do personagem.
        mira = bpy.data.objects.new("MiraCamera", None)
        bpy.context.collection.objects.link(mira)
        mira.parent = seguir
        mira.location = (0, 0, 1.2)
        c = cam.constraints.new("TRACK_TO")
        c.target = mira
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
    else:
        rastrear(cam, Vector((0, 0, 1)))
    return cam


def montar(config):
    """Cria a cena inteira a partir da configuração."""
    limpar_cena()
    cena = bpy.context.scene
    cena.frame_start = 1
    cena.frame_end = int(config["duracao_s"] * config["fps"])
    cena.render.fps = config["fps"]

    criar_chao(config.get("tamanho_chao", 20), config.get("cor_chao", (0.35, 0.32, 0.3)))
    criar_luzes()

    alvo_camera = None
    for p in config["personagens"]:
        obj = criar_personagem(p["nome"], p["cor_corpo"], p["cor_cabeca"], p.get("altura", 1.7))
        if "caminho" in p:
            animar_caminho(obj, p["caminho"], cena.frame_start, cena.frame_end)
        else:
            obj.location = (*p.get("posicao", (0, 0)), 0)
        if p.get("camera_segue"):
            alvo_camera = obj

    criar_camera(config["camera"]["posicao"], seguir=alvo_camera,
                 lente=config["camera"].get("lente", 35))
    return cena
