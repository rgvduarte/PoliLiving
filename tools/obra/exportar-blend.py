#!/usr/bin/env python3
"""Exporta a animação da construção para um ficheiro .blend com a animação em chaves (keyframes).

A animação de montagem.py é procedimental: em cada imagem o guião põe a cena no instante t (Obra.aplica). Este programa
percorre as imagens dos capítulos pedidos, pela ordem de obra, e grava em chaves a posição, rotação, escala, visibilidade e
propriedades numéricas de cada peça, mais a câmara. A interpolação é constante, como no filme (uma pose por imagem).

Corre com o Python que tem o módulo bpy (Blender 5.3 ou superior), na pasta tools/obra:

  POLI_OBRA=<pasta de trabalho> python tools/obra/exportar-blend.py --saida construcao.blend
  ... --capitulos terreno,nucleo,paredes,lajes,fachada,varandas      (a ordem de obra do filme do site; é a predefinição)
  ... --passo 2                                                       (uma chave em cada 2 imagens, ficheiro mais pequeno)

Limites: o que o guião faz por função (e não por valor) não fica em chaves; a lista sai no fim. As texturas ficam empacotadas.
"""
import argparse, os, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import montagem as M


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--capitulos', default=','.join(M.MONTAGEM))
    a.add_argument('--saida', required=True)
    a.add_argument('--passo', type=int, default=1)
    a.add_argument('--perfil', default='final')
    a = a.parse_args()
    caps = a.capitulos.split(',')
    M._blender()
    bpy, B, Vector = M.bpy, M.B, M.Vector
    s = M.prepara(a.perfil, 0)
    try:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'CONSTANT'
    except Exception:
        pass
    obra = M.Obra()
    B.luz(M.CAPITULOS[caps[0]]['hora'])
    cena = bpy.context.scene

    estado = {}        # objeto -> última pose gravada
    chaves = 0
    funcoes = set()    # propriedades por função, que não se gravam

    def pose(o, props):
        return (tuple(o.location), tuple(o.rotation_euler), tuple(o.scale), o.hide_render,
                tuple((p, float(o[p])) for p in sorted(props) if p in o))

    def grava(o, props, f):
        nonlocal chaves
        for c in ('location', 'rotation_euler', 'scale', 'hide_render', 'hide_viewport'):
            o.keyframe_insert(c, frame=f)
        for p in props:
            if p in o:
                try:
                    o.keyframe_insert('["%s"]' % p, frame=f)
                except Exception:
                    funcoes.add(p)
        chaves += 1

    def grava_camara(o, f):
        nonlocal chaves
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_euler', frame=f)
        for c in ('lens', 'shift_x', 'shift_y'):
            o.data.keyframe_insert(c, frame=f)
        chaves += 1

    cam_pose = None
    f = 1
    t0 = time.time()
    for cap in caps:
        n = M.n_imagens(cap)
        dt = M.CAPITULOS[cap]['dur'] / (n - 1)
        for i in range(n):
            if i % a.passo and i != n - 1:
                continue
            novo = obra.estado(cap, i * dt)
            props = {}
            for o, e in novo.items():
                ps = set()
                for p, v in e.items():
                    if p in ('ver', 'd', 'rot', 'esc'):
                        continue
                    if callable(v):
                        funcoes.add(p)
                    else:
                        ps.add(p)
                props[o] = ps
            obra.aplica(cap, i * dt)
            M.poe_camara(M.camara_em(cap, i * dt))
            for o in novo:
                for q in [o] + obra.filhos[o]:
                    p = pose(q, props[o])
                    if estado.get(q) != p:
                        grava(q, props[o], f)
                        estado[q] = p
            c = cena.camera
            cp = (tuple(c.location), tuple(c.rotation_euler), c.data.lens, c.data.shift_x, c.data.shift_y)
            if cp != cam_pose:
                grava_camara(c, f)
                cam_pose = cp
            f += 1
        print('%s: até à imagem %d, %d chaves, %.0f s' % (cap, f - 1, chaves, time.time() - t0), flush=True)

    # interpolação constante em tudo (uma pose por imagem, como no filme)
    for ac in bpy.data.actions:
        curvas = list(getattr(ac, 'fcurves', []))
        for camada in getattr(ac, 'layers', []):
            for faixa in camada.strips:
                for saco in faixa.channelbags:
                    curvas += list(saco.fcurves)
        for fc in curvas:
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'
    cena.frame_start, cena.frame_end, cena.frame_current = 1, f - 1, 1
    cena.render.fps = M.IPS
    # texturas de vírgula flutuante em meia precisão com DWAA: o ficheiro fica cerca de metade, sem diferença visível
    pasta_tex = os.path.join(os.path.dirname(os.path.abspath(a.saida)), 'texturas-leves')
    os.makedirs(pasta_tex, exist_ok=True)
    ist = cena.render.image_settings
    ist.file_format, ist.exr_codec, ist.color_depth, ist.color_mode = 'OPEN_EXR', 'DWAA', '16', 'RGBA'
    for im in list(bpy.data.images):
        if im.size[0] == 0 or not im.name.lower().endswith(('.exr', '.hdr')):
            continue
        dst = os.path.join(pasta_tex, os.path.splitext(im.name)[0] + '.exr')
        im.save_render(dst, scene=cena)
        if im.packed_file:
            im.unpack(method='REMOVE')
        im.filepath = dst
        im.reload()
    try:
        bpy.ops.file.pack_all()
    except Exception as e:
        print('empacotar texturas:', e)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.saida), compress=True)
    print('GRAVADO %s  (%d imagens, %d objetos com chaves, %.0f s)' % (a.saida, f - 1, len(estado), time.time() - t0))
    if funcoes:
        print('não gravado em chaves (propriedades por função):', ', '.join(sorted(funcoes)))


if __name__ == '__main__':
    main()
