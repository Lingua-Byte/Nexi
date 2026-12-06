"""Ateliê — funções curtas para o Claude Code montar cenas no Blender por script.

Roda dentro do Blender (bpy). O scripts/blender.sh já coloca esta pasta no sys.path,
então um script de cena começa com:

    import atelie as a
    a.limpar()
    ...

Pensado para Blender 4.2 LTS ou mais novo (testar a versão com `blender --version`).
Cada função devolve o objeto que criou, para encadear ajustes.
"""
import json
import math
import os

import bpy
from mathutils import Vector

# ——— cena ———

def limpar(unidade="METRIC"):
    """Cena vazia de fábrica (sem o cubo, a luz e a câmera padrão)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cena = bpy.context.scene
    cena.unit_settings.system = unidade
    if cena.world is None:
        cena.world = bpy.data.worlds.new("Mundo")
    return cena


def abrir(caminho):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(caminho))
    return bpy.context.scene


def salvar(caminho):
    """Salva o .blend (o autor pode abrir depois no Blender com janela)."""
    caminho = os.path.abspath(caminho)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=caminho)
    print(f"[atelie] salvo: {caminho}")
    return caminho


# ——— modelar ———

def _novo(op, nome, local, escala, rot, **kw):
    op(location=local, **kw)
    obj = bpy.context.active_object
    obj.name = nome
    obj.scale = escala if isinstance(escala, (tuple, list)) else (escala,) * 3
    obj.rotation_euler = [math.radians(g) for g in rot]
    return obj


def cubo(nome="Cubo", local=(0, 0, 0), escala=1, rot=(0, 0, 0), tamanho=1):
    return _novo(bpy.ops.mesh.primitive_cube_add, nome, local, escala, rot, size=tamanho)


def esfera(nome="Esfera", local=(0, 0, 0), escala=1, rot=(0, 0, 0), raio=0.5, segmentos=64):
    return _novo(bpy.ops.mesh.primitive_uv_sphere_add, nome, local, escala, rot,
                 radius=raio, segments=segmentos, ring_count=segmentos // 2)


def cilindro(nome="Cilindro", local=(0, 0, 0), escala=1, rot=(0, 0, 0), raio=0.5, altura=1, lados=64):
    return _novo(bpy.ops.mesh.primitive_cylinder_add, nome, local, escala, rot,
                 radius=raio, depth=altura, vertices=lados)


def toro(nome="Toro", local=(0, 0, 0), escala=1, rot=(0, 0, 0), raio=0.5, espessura=0.15):
    return _novo(bpy.ops.mesh.primitive_torus_add, nome, local, escala, rot,
                 major_radius=raio, minor_radius=espessura)


def plano(nome="Chao", local=(0, 0, 0), escala=1, rot=(0, 0, 0), tamanho=10):
    return _novo(bpy.ops.mesh.primitive_plane_add, nome, local, escala, rot, size=tamanho)


def texto(conteudo, nome="Texto", local=(0, 0, 0), rot=(90, 0, 0), tamanho=1, espessura=0.1):
    bpy.ops.object.text_add(location=local)
    obj = bpy.context.active_object
    obj.name = nome
    obj.data.body = conteudo
    obj.data.size = tamanho
    obj.data.extrude = espessura
    obj.data.align_x = "CENTER"
    obj.rotation_euler = [math.radians(g) for g in rot]
    return obj


def suavizar(obj, angulo=None):
    """Sombreamento suave. Com `angulo` (graus), mantém quinas acima dele marcadas."""
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
        if angulo is not None:
            with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj],
                                           selected_editable_objects=[obj]):
                try:
                    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angulo))   # 4.1+
                except AttributeError:
                    obj.data.use_auto_smooth = True                                     # até 4.0
                    obj.data.auto_smooth_angle = math.radians(angulo)
    return obj


def modificador(obj, tipo, nome=None, **props):
    """Ex.: modificador(obj, 'BEVEL', width=0.02, segments=3)
           modificador(obj, 'SUBSURF', levels=2, render_levels=2)
           modificador(obj, 'SOLIDIFY', thickness=0.03)
           modificador(obj, 'ARRAY', count=5, relative_offset_displace=(1.2, 0, 0))"""
    m = obj.modifiers.new(nome or tipo.title(), tipo)
    for k, v in props.items():
        setattr(m, k, v)
    return m


def aplicar(obj, mod):
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def booleano(obj, cortador, operacao="DIFFERENCE", aplicar_ja=True, esconder_cortador=True):
    """operacao: DIFFERENCE (furar), UNION (juntar), INTERSECT (só o que se cruza)."""
    m = modificador(obj, "BOOLEAN", operation=operacao, object=cortador)
    if hasattr(m, "solver"):
        m.solver = "EXACT"
    if aplicar_ja:
        aplicar(obj, m)
    if esconder_cortador:
        cortador.hide_render = True
        cortador.hide_viewport = True
    return obj


def juntar(objs, nome=None):
    alvo = objs[0]
    with bpy.context.temp_override(active_object=alvo, object=alvo, selected_objects=objs,
                                   selected_editable_objects=objs):
        bpy.ops.object.join()
    if nome:
        alvo.name = nome
    return alvo


def pai(filho, mae):
    filho.parent = mae
    filho.matrix_parent_inverse = mae.matrix_world.inverted()
    return filho


# ——— materiais ———

def _entrada(no, *nomes):
    for n in nomes:
        if n in no.inputs:
            return no.inputs[n]
    return None


def material(nome, cor=(0.8, 0.8, 0.8), metal=0.0, rugosidade=0.5, emissao=None, forca_emissao=0.0,
             transmissao=0.0, ior=1.45, alfa=1.0):
    """Material PBR (Principled BSDF). Cores em RGB de 0 a 1 (linear).
    Vidro: transmissao=1, rugosidade=0.05. Metal: metal=1, rugosidade 0.2–0.4.
    Luz neon: emissao=(1, 0.2, 0.6), forca_emissao=5."""
    mat = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    _entrada(bsdf, "Base Color").default_value = (*cor, 1.0)
    _entrada(bsdf, "Metallic").default_value = metal
    _entrada(bsdf, "Roughness").default_value = rugosidade
    _entrada(bsdf, "IOR").default_value = ior
    t = _entrada(bsdf, "Transmission Weight", "Transmission")
    if t:
        t.default_value = transmissao
    if emissao:
        _entrada(bsdf, "Emission Color", "Emission").default_value = (*emissao, 1.0)
        e = _entrada(bsdf, "Emission Strength")
        if e:
            e.default_value = forca_emissao or 1.0
    if alfa < 1:
        _entrada(bsdf, "Alpha").default_value = alfa
    return mat


def hex_rgb(h):
    """'#FF5A36' → cor linear (o Blender trabalha em linear, não em sRGB)."""
    h = h.lstrip("#")
    def lin(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(h[i:i + 2]) for i in (0, 2, 4))


def textura_ruido(mat, escala=5.0, cor_a=(0.1, 0.1, 0.1), cor_b=(0.8, 0.8, 0.8), relevo=0.2):
    """Troca a cor lisa por manchas procedurais (pedra, concreto, couro) com relevo."""
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    ruido = nt.nodes.new("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = escala
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].color = (*cor_a, 1)
    rampa.color_ramp.elements[1].color = (*cor_b, 1)
    nt.links.new(ruido.outputs["Fac"], rampa.inputs["Fac"])
    nt.links.new(rampa.outputs["Color"], bsdf.inputs["Base Color"])
    if relevo:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = relevo
        nt.links.new(ruido.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def pintar(obj, mat):
    """Põe o material no objeto (substitui o primeiro slot)."""
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    return obj


# ——— luz, céu e câmera ———

def _mirar(obj, alvo):
    direcao = Vector(alvo) - obj.location
    obj.rotation_euler = direcao.to_track_quat("-Z", "Y").to_euler()


def luz(tipo="AREA", local=(4, -4, 5), alvo=(0, 0, 0), forca=500, cor=(1, 1, 1), tamanho=2, nome=None):
    """tipo: AREA (suave), POINT, SPOT, SUN (forca do sol: 2–5)."""
    dados = bpy.data.lights.new(nome or f"Luz{tipo.title()}", tipo)
    dados.energy = forca
    dados.color = cor
    if tipo == "AREA":
        dados.size = tamanho
    obj = bpy.data.objects.new(dados.name, dados)
    bpy.context.collection.objects.link(obj)
    obj.location = local
    _mirar(obj, alvo)
    return obj


def luz_tres_pontos(alvo=(0, 0, 0), distancia=5, forca=None):
    """Principal (forte, quente), preenchimento (fraca, fria) e contra-luz (recorta a silhueta).
    Sem `forca`, usa a regra de partida 15 × distancia² (a luz cai com o quadrado da distância)."""
    x, y, z = alvo
    d = distancia
    forca = forca or 15 * d * d
    return [
        luz("AREA", (x + d * .8, y - d * .8, z + d * .9), alvo, forca, (1, .95, .88), d * .5, "Principal"),
        luz("AREA", (x - d, y - d * .5, z + d * .4), alvo, forca * .35, (.85, .9, 1), d * .7, "Preenchimento"),
        luz("AREA", (x, y + d, z + d * .8), alvo, forca * .8, (1, 1, 1), d * .3, "ContraLuz"),
    ]


def ceu(cor=(0.05, 0.05, 0.06), forca=1.0):
    """Fundo/ambiente de cor lisa (ilumina um pouco a cena)."""
    mundo = bpy.context.scene.world or bpy.data.worlds.new("Mundo")
    bpy.context.scene.world = mundo
    mundo.use_nodes = True
    fundo = mundo.node_tree.nodes.get("Background")
    fundo.inputs["Color"].default_value = (*cor, 1)
    fundo.inputs["Strength"].default_value = forca
    return mundo


def camera(local=(6, -6, 4), alvo=(0, 0, 0), lente=50, nome="Camera"):
    dados = bpy.data.cameras.new(nome)
    dados.lens = lente
    obj = bpy.data.objects.new(nome, dados)
    bpy.context.collection.objects.link(obj)
    obj.location = local
    _mirar(obj, alvo)
    bpy.context.scene.camera = obj
    return obj


def caixa_da_cena(objs=None):
    """Centro e raio de tudo o que aparece no render (meshes, curvas, textos)."""
    objs = objs or [o for o in bpy.context.scene.objects
                    if o.type in {"MESH", "CURVE", "FONT", "SURFACE", "META"} and not o.hide_render]
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    if not pts:
        return Vector((0, 0, 0)), 1.0
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    centro = (lo + hi) / 2
    return centro, max((hi - lo).length / 2, 0.01)


def enquadrar(direcao=(1, -1, 0.6), lente=50, folga=1.15, objs=None):
    """Cria (ou move) a câmera para caber tudo na imagem, olhando de `direcao`.
    Mede onde os cantos dos objetos caem na imagem e ajusta a distância até ocupar 1/folga do quadro."""
    from bpy_extras.object_utils import world_to_camera_view
    cena = bpy.context.scene
    objs = objs or [o for o in cena.objects
                    if o.type in {"MESH", "CURVE", "FONT", "SURFACE", "META"} and not o.hide_render]
    centro, raio = caixa_da_cena(objs)
    cam = cena.camera or camera(lente=lente)
    cam.data.lens = lente
    fov = min(cam.data.angle_x, cam.data.angle_y)
    d = Vector(direcao).normalized()
    dist = raio * folga / math.sin(fov / 2)
    cantos = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    for _ in range(4):
        cam.location = centro + d * dist
        _mirar(cam, centro)
        bpy.context.view_layer.update()
        if not cantos:
            break
        pts = [world_to_camera_view(cena, cam, p) for p in cantos]
        if min(p.z for p in pts) <= 0:      # algum canto atrás da câmera: afasta
            dist *= 1.5
            continue
        xs, ys = [p.x for p in pts], [p.y for p in pts]
        # recentraliza na imagem e mede quanto do quadro está ocupado
        meio = (max(xs) + min(xs)) / 2 - 0.5, (max(ys) + min(ys)) / 2 - 0.5
        ocupa = max(max(xs) - min(xs), max(ys) - min(ys))
        alvo = 1 / folga
        dist *= max(0.2, ocupa / alvo)
        direita = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
        cima = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
        largura = 2 * dist * math.tan(fov / 2)
        centro = centro + direita * meio[0] * largura + cima * meio[1] * largura
    return cam


def chao_infinito(cor=(0.9, 0.9, 0.88), tamanho=40):
    """Fundo de estúdio: chão que sobe numa curva atrás do objeto (sem linha do horizonte).
    `tamanho` ≈ 20–30 × o tamanho do objeto (caneca de 0,1 m → tamanho=3)."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=tamanho, location=(0, 0, 0))
    p = bpy.context.active_object
    p.name = "Estudio"
    meia = tamanho / 2
    for v in p.data.vertices:
        if v.co.y > 0:
            v.co.z = (v.co.y / meia) ** 2 * tamanho * 0.4
    for f in p.data.polygons:
        f.use_smooth = True
    pintar(p, material("Estudio", cor, rugosidade=0.8))
    return p


# ——— animar ———

def linear():
    """Chaves novas com velocidade constante (giro sem acelerar/frear)."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"


def suave():
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"


def chave(obj, propriedade, quadro, valor=None, indice=-1):
    """Ex.: chave(cubo, 'location', 1, (0, 0, 0)); chave(cubo, 'location', 48, (0, 0, 2))
    rotation_euler em graus: chave(obj, 'rotation_euler', 1, (0, 0, 90))."""
    if valor is not None:
        if propriedade == "rotation_euler":
            valor = [math.radians(g) for g in valor]
        setattr(obj, propriedade, valor)
    obj.keyframe_insert(data_path=propriedade, frame=quadro, index=indice)
    return obj


def quadros(inicio=1, fim=120, fps=24):
    c = bpy.context.scene
    c.frame_start, c.frame_end = inicio, fim
    c.render.fps = fps
    return c


def girar_360(quadros_total=120, objs=None):
    """Vitrine: a câmera dá uma volta inteira em torno da cena, em velocidade constante."""
    centro, _ = caixa_da_cena(objs)
    cam = bpy.context.scene.camera or enquadrar(objs=objs)
    eixo = bpy.data.objects.new("EixoGiro", None)
    bpy.context.collection.objects.link(eixo)
    eixo.location = centro
    pai(cam, eixo)
    quadros(1, quadros_total)
    linear()
    chave(eixo, "rotation_euler", 1, (0, 0, 0))
    chave(eixo, "rotation_euler", quadros_total + 1, (0, 0, 360))
    suave()
    return eixo


# ——— render ———

def _motor(preferido):
    nomes = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    if preferido == "EEVEE":
        for n in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            if n in nomes:
                return n
    if preferido == "WORKBENCH":
        return "BLENDER_WORKBENCH"
    return "CYCLES"


def configurar_render(motor="CYCLES", resolucao=(1280, 720), amostras=64, transparente=False, gpu=False):
    """CYCLES funciona em qualquer máquina, inclusive sem placa de vídeo (padrão seguro).
    EEVEE é mais rápido mas precisa de OpenGL; WORKBENCH é o rascunho cinza instantâneo."""
    c = bpy.context.scene
    c.render.engine = _motor(motor)
    c.render.resolution_x, c.render.resolution_y = resolucao
    c.render.resolution_percentage = 100
    c.render.film_transparent = transparente
    if c.render.engine == "CYCLES":
        c.cycles.samples = amostras
        c.cycles.device = "GPU" if gpu else "CPU"
        try:
            c.cycles.use_denoising = True
        except AttributeError:
            pass
    elif c.render.engine.startswith("BLENDER_EEVEE"):
        try:
            c.eevee.taa_render_samples = amostras
        except AttributeError:
            pass
    try:
        c.view_settings.view_transform = "AgX"      # 4.0+: cores mais naturais
    except TypeError:
        c.view_settings.view_transform = "Filmic"
    return c


def render(caminho="render/imagem.png", **cfg):
    """Renderiza uma imagem. Depois, olhe o PNG (ferramenta Read) e corrija o que estiver feio."""
    if cfg:
        configurar_render(**cfg)
    caminho = os.path.abspath(caminho)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    c = bpy.context.scene
    if c.camera is None:
        enquadrar()
    c.render.image_settings.file_format = "PNG"
    c.render.filepath = caminho
    bpy.ops.render.render(write_still=True)
    print(f"[atelie] render: {caminho}")
    return caminho


def rascunho(caminho="render/rascunho.png"):
    """Render rápido e pequeno para conferir composição antes do render bom."""
    return render(caminho, motor="CYCLES", resolucao=(640, 360), amostras=12)


def render_animacao(pasta="render/quadros", video=False):
    """Quadros PNG numerados (padrão) ou um MP4 (video=True, precisa do FFmpeg do Blender)."""
    c = bpy.context.scene
    pasta = os.path.abspath(pasta)
    os.makedirs(pasta, exist_ok=True)
    s = c.render.image_settings
    if video:
        if hasattr(s, "media_type"):          # 5.0+
            s.media_type = "VIDEO"
        s.file_format = "FFMPEG"
        c.render.ffmpeg.format = "MPEG4"
        c.render.ffmpeg.codec = "H264"
        c.render.filepath = os.path.join(pasta, "animacao.mp4")
    else:
        s.file_format = "PNG"
        c.render.filepath = os.path.join(pasta, "q_")
    bpy.ops.render.render(animation=True)
    print(f"[atelie] animação: {c.render.filepath}")
    return c.render.filepath


# ——— exportar ———

def exportar(caminho, so_selecionados=False):
    """Escolhe o formato pela extensão: .glb/.gltf (web, Godot, three.js), .fbx (Unity, Unreal),
    .obj, .stl (impressão 3D), .usd/.usdz (Apple, Omniverse)."""
    caminho = os.path.abspath(caminho)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    ext = os.path.splitext(caminho)[1].lower()
    sel = so_selecionados
    if ext in (".glb", ".gltf"):
        bpy.ops.export_scene.gltf(filepath=caminho, use_selection=sel,
                                  export_format="GLB" if ext == ".glb" else "GLTF_SEPARATE")
    elif ext == ".fbx":
        bpy.ops.export_scene.fbx(filepath=caminho, use_selection=sel, apply_unit_scale=True)
    elif ext == ".obj":
        bpy.ops.wm.obj_export(filepath=caminho, export_selected_objects=sel)
    elif ext == ".stl":
        if hasattr(bpy.ops.wm, "stl_export"):
            bpy.ops.wm.stl_export(filepath=caminho, export_selected_objects=sel)
        else:
            bpy.ops.export_mesh.stl(filepath=caminho, use_selection=sel)
    elif ext in (".usd", ".usdc", ".usda", ".usdz"):
        bpy.ops.wm.usd_export(filepath=caminho, selected_objects_only=sel)
    else:
        raise ValueError(f"formato não suportado: {ext}")
    print(f"[atelie] exportado: {caminho}")
    return caminho


def glb_para_json(glb, saida=None):
    """Converte um .glb no mesmo modelo em glTF de texto (JSON com os dados em base64).
    Serve para hospedagens que só aceitam texto/JSON; o GLTFLoader do three.js lê igual."""
    import base64
    import struct
    with open(glb, "rb") as f:
        dados = f.read()
    assert dados[:4] == b"glTF", "não é um .glb"
    tam_json = struct.unpack_from("<I", dados, 12)[0]
    doc = json.loads(dados[20:20 + tam_json])
    resto = dados[20 + tam_json:]
    if resto:
        tam_bin = struct.unpack_from("<I", resto, 0)[0]
        doc["buffers"][0]["uri"] = "data:application/octet-stream;base64," + base64.b64encode(resto[8:8 + tam_bin]).decode()
    saida = saida or os.path.splitext(glb)[0] + ".json"
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"))
    print(f"[atelie] glTF em JSON: {saida}")
    return saida


# ——— inspecionar ———

def inspecionar(caminho_json=None):
    """Descreve a cena em JSON (objetos, tamanhos, materiais, modificadores, câmera, render).
    É assim que o Claude 'vê' um .blend sem abrir a janela."""
    c = bpy.context.scene
    objs = []
    for o in c.objects:
        item = {
            "nome": o.name, "tipo": o.type,
            "local": [round(v, 3) for v in o.location],
            "rot_graus": [round(math.degrees(v), 1) for v in o.rotation_euler],
            "escala": [round(v, 3) for v in o.scale],
            "dimensoes": [round(v, 3) for v in o.dimensions],
            "pai": o.parent.name if o.parent else None,
            "visivel_no_render": not o.hide_render,
        }
        if o.type == "MESH":
            item["vertices"] = len(o.data.vertices)
            item["faces"] = len(o.data.polygons)
            item["materiais"] = [m.name for m in o.data.materials if m]
            item["modificadores"] = [f"{m.name} ({m.type})" for m in o.modifiers]
        if o.type == "LIGHT":
            item["luz"] = {"tipo": o.data.type, "forca": o.data.energy}
        if o.type == "CAMERA":
            item["lente_mm"] = o.data.lens
        if o.animation_data and o.animation_data.action:
            item["animado"] = o.animation_data.action.name
        objs.append(item)
    info = {
        "blender": bpy.app.version_string,
        "arquivo": bpy.data.filepath or None,
        "cena": c.name,
        "camera": c.camera.name if c.camera else None,
        "motor": c.render.engine,
        "resolucao": [c.render.resolution_x, c.render.resolution_y],
        "quadros": [c.frame_start, c.frame_end, c.render.fps],
        "objetos": objs,
    }
    txt = json.dumps(info, ensure_ascii=False, indent=2)
    if caminho_json:
        with open(caminho_json, "w", encoding="utf-8") as f:
            f.write(txt)
    print(txt)
    return info
