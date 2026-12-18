"""Blender CLI scaffold for straight metric walls with real openings.
Load as a module and call build(data) to extend in a custom generator.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon


def num(x, positive=False):
    if type(x) not in (int, float) or not math.isfinite(x) or (positive and x <= 0):
        raise ValueError(f"Invalid dimension {x!r}")
    return x


def pair(p):
    x, y = p
    return num(x), num(y)


def material(key, rgb, roughness=.65, alpha=1):
    m = bpy.data.materials.new(key)
    m.diffuse_color = (*rgb, alpha)
    m.use_nodes = True
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Alpha'].default_value = alpha
    return m


def node(name, parent=None, at=(0, 0, 0), mesh=None):
    if not name or len(name.encode('utf-8')) > 63 or bpy.data.objects.get(name):
        raise ValueError(f"Choose a short unique object ID for {name!r}")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = at
    return obj


def solid(parent, name, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    if mesh.validate():
        raise ValueError(f"Invalid mesh {name}")
    mesh.update()
    mesh.materials.append(mat)
    return node(name, parent, mesh=mesh)


def block(parent, tag, mat, x, X, y, Y, z, Z):
    if min(X-x, Y-y, Z-z) < 1e-6:
        raise ValueError(f"Check dimensions of {parent.name}/{tag}")
    verts = [(a,b,c) for c in (z,Z) for a,b in [(x,y),(X,y),(X,Y),(x,Y)]]
    faces = [(3,2,1,0),(4,5,6,7)] + [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    return solid(parent, parent.name+'/'+tag, verts, faces, mat)


def slab(parent, rec, ceiling, mats):
    # Simple CCW polygon. A stairwell is left clear by using multiple adjacent slabs.
    xy = [pair(p) for p in rec['outline']]
    n = len(xy)
    area2 = sum(xy[i-1][0]*p[1]-xy[i-1][1]*p[0] for i,p in enumerate(xy))
    if n < 3 or len(set(xy)) != n or area2 < 1e-6:
        raise ValueError("Use simple counterclockwise outlines with no repeated end")
    points = [Vector((x,y,0)) for x,y in xy]
    triangles = tessellate_polygon([points])
    if len(triangles) != n-2:
        raise ValueError("Check polygon for crossings or redundant points")
    ids = {tuple(p):i for i,p in enumerate(points)}
    top = [[ids[tuple(v)] if not isinstance(v,int) else v for v in tri] for tri in triangles]
    kind = rec['kind']
    if kind not in ('floor','ceiling'):
        raise ValueError("Slab kind must be floor or ceiling")
    t = num(rec['thickness'], True)
    low = num(rec.get('z', 0 if kind == 'floor' else ceiling)) - (t if kind == 'floor' else 0)
    verts = [(x,y,z) for z in (low,low+t) for x,y in xy]
    faces = [t[::-1] for t in top] + [[i+n for i in t] for t in top]
    faces.extend((i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n))
    solid(parent, rec['id'], verts, faces, mats[kind])


def cut_wall(parent, length, half, height, cuts, mat):
    # Boundary faces for each occupied cell. Omit internal faces at lintels and sills.
    xs = sorted({0, length} | {v for a,b,c,d in cuts for v in (a,b)})
    zs = sorted({0, height} | {v for a,b,c,d in cuts for v in (c,d)})
    cells = set()
    for i, x in enumerate(xs[:-1]):
        for j, z in enumerate(zs[:-1]):
            if not any(a <= x < b and c <= z < d for a,b,c,d in cuts):
                cells.add((i,j))
    verts, faces, index = [], [], {}
    for i,j in sorted(cells):
        corners = []
        for z in zs[j:j+2]:
            for x,y in [(xs[i],-half),(xs[i+1],-half),(xs[i+1],half),(xs[i],half)]:
                p = (x,y,z)
                if p not in index:
                    index[p] = len(verts)
                    verts.append(p)
                corners.append(index[p])
        for neighbor, face in [(None,(0,1,5,4)),(None,(2,3,7,6)),
                               ((i,j-1),(3,2,1,0)),((i,j+1),(4,5,6,7)),
                               ((i-1,j),(3,0,4,7)),((i+1,j),(1,2,6,5))]:
            if neighbor not in cells:
                faces.append([corners[k] for k in face])
    if verts:
        solid(parent, parent.name+'/body', verts, faces, mat)


def opening(wall, op, x, w, base, h, half, mats):
    kind = op['kind']
    group = node(op['id'], wall, (x,0,base))
    def part(tag, key, *dims):
        return block(group, tag, mats[key], *dims)
    if kind == 'passage':
        return
    if kind == 'window':
        leaves = op['leaves']
        if type(leaves) is not int or leaves < 1:
            raise ValueError("Specify a positive number of glazed sections")
        r = num(op.get('frame', .045), True)
        depth = min(.036, half*.85)
        inset = num(op.get('inset', 0))
        if abs(inset)+depth > half+1e-7:
            raise ValueError("Window centre falls outside wall")
        a,b = inset-depth, inset+depth
        for tag,l,u in [('sill',0,r),('head',h-r,h)]:
            part(tag, 'trim', 0,w,a,b,l,u)
        pitch = (w-r)/leaves
        for i in range(leaves+1):
            t = pitch*i
            part('bar'+str(i), 'trim', t,t+r,a,b,r,h-r)
            if i < leaves:
                part('pane'+str(i), 'glass', t+r,t+pitch,inset-.004,inset+.004,r,h-r)
        return
    if kind != 'door':
        raise ValueError(f"Unknown opening {kind}")
    hinge, flush = op['hinge'], op['flush']
    if hinge not in ('start','end') or flush not in ('left','right','middle'):
        raise ValueError("Check hinge and flush side against the directed wall")
    thick = num(op.get('leaf_depth', .04), True)
    if thick > half*2:
        raise ValueError("Leaf exceeds wall depth")
    y = (half-thick/2)*{'left':1,'right':-1,'middle':0}[flush]
    # The closed face is flush on the specified side. The opposing reveal stays visible.
    pivot = node(group.name+'/pivot', group, (.004 if hinge=='start' else w-.004, y, 0))
    u = 0 if hinge=='start' else .008-w
    block(pivot,'leaf',mats['wall'],u,u+w-.008,-thick/2,thick/2,.01,h-.004)
    # Opposite-side architrave is opt-in. Keep the clear width and opening height intact.
    if 'casing' in op:
        if flush == 'middle':
            raise ValueError("Select the flush side before adding the opposite casing")
        r = num(op['casing'], True)
        a,b = (-half-.012,-half) if flush=='left' else (half,half+.012)
        for tag,l,t in [('start',-r,0),('end',w,w+r)]:
            part(tag, 'trim', l,t,a,b,0,h)
        part('head','trim',-r,w+r,a,b,h,h+r)


def build(data):
    if data['unit'] != 'm' or not data['levels']:
        raise ValueError("Use metres and at least one level")
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    mats = {'wall':material('Plaster', (.81,.80,.77)),
            'floor':material('Floor', (.39,.35,.30)),
            'ceiling':material('Ceiling', (.89,.88,.86)),
            'trim':material('Frame', (.13,.14,.15), .36),
            'glass':material('Glass', (.50,.68,.78), .12,.22)}
    for level in data['levels']:
        root = node(level['id'], at=(0,0,num(level['z'])))
        height = num(level['height'], True)
        if not level['walls']:
            raise ValueError("Empty level")
        for rec in level.get('slabs', []):
            slab(root, rec, height, mats)
        for wall in level['walls']:
            x,y = pair(wall['start'])
            X,Y = pair(wall['end'])
            length = num(math.hypot(X-x, Y-y), True)
            half = num(wall['thickness'], True)/2
            top = num(wall.get('height',height), True)
            group = node(wall['id'], root, (x,y,0))
            group.rotation_euler.z = math.atan2(Y-y, X-x)
            cuts = []
            for op in wall.get('openings', []):
                a, c = num(op['offset']), num(op['sill'])
                w, h = num(op['width'], True), num(op['height'], True)
                b,d = a+w,c+h
                if a<0 or c<0 or b>length+1e-7 or d>top+1e-7:
                    raise ValueError('Opening out of bounds '+op['id'])
                if abs(b-length)<1e-7:
                    b = length
                if abs(d-top)<1e-7:
                    d = top
                for l,r,z,Z in cuts:
                    if min(r,b)-max(l,a)>1e-7 and min(Z,d)-max(z,c)>1e-7:
                        raise ValueError('Overlapping opening '+op['id'])
                cuts.append((a,b,c,d))
                opening(group,op,a,w,c,h,half,mats)
            cut_wall(group,length,half,top,cuts,mats['wall'])
    bpy.context.view_layer.update()
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not bpy.app.background or '--factory-startup' not in sys.argv or bpy.data.filepath:
        parser.error('Run in an empty Blender background process with --factory-startup')
    args.out.mkdir(exist_ok=True, parents=True)
    blend, glb = [(args.out / ('shell.'+ext)).resolve() for ext in ('blend','glb')]
    if blend.exists() or glb.exists():
        parser.error('Choose an output directory without prior shell files')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build(json.loads(args.spec.read_text('utf-8-sig')))
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(blend)):
        raise RuntimeError("BLEND save failed")
    if 'FINISHED' not in bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', export_yup=True):
        raise RuntimeError("GLB export failed")
    print("Editable shell and metric GLB saved")


if __name__ == '__main__':
    main()
