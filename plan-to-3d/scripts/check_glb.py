#!/usr/bin/env python3
"""Measure static exported GLB geometry in plan metres. Python standard library only."""
import argparse
import json
import math
from pathlib import Path
import struct
import sys

IDENTITY = (1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1)


def multiply(a,b):
    return [sum(a[i+4*k]*b[k+4*j] for k in range(4)) for j in range(4) for i in range(4)]


def local(node):
    if 'matrix' in node:
        return node['matrix']
    x,y,z,w = node.get('rotation', (0,0,0,1))
    sx,sy,sz = node.get('scale', (1,1,1))
    tx,ty,tz = node.get('translation', (0,0,0))
    return [(1-2*(y*y+z*z))*sx, 2*(x*y+z*w)*sx, 2*(x*z-y*w)*sx, 0,
            2*(x*y-z*w)*sy, (1-2*(x*x+z*z))*sy, 2*(y*z+x*w)*sy, 0,
            2*(x*z+y*w)*sz, 2*(y*z-x*w)*sz, (1-2*(x*x+y*y))*sz, 0,
            tx,ty,tz,1]


def read(path):
    with path.open('rb') as f:
        header = struct.unpack('<4sIII4s', f.read(20))
        magic, version, size, n, kind = header
        if magic != b'glTF' or version != 2 or size != path.stat().st_size or kind != b'JSON':
            raise ValueError('Expected GLB 2.0 with a JSON header')
        g = json.loads(f.read(n))
        n, kind = struct.unpack('<I4s', f.read(8))
        if kind != b'BIN\0' or 'uri' in g['buffers'][0]:
            raise ValueError('Embed geometry in the GLB')
        base = f.tell()
        if base+n > size:
            raise ValueError('Truncated binary chunk')
    return g, base, n


def tree(g):
    # Store every named ancestor so an object can include its child parts.
    items = {}
    seen = set()

    def visit(i, parent, names):
        if i in seen:
            raise ValueError('Cycle or repeated node')
        seen.add(i)
        node = g['nodes'][i]
        matrix = multiply(parent, local(node))
        if 'name' in node:
            if node['name'] in items:
                raise ValueError('Rename duplicate node '+node['name'])
            items[node['name']] = []
            names = names + [node['name']]
        if 'mesh' in node:
            for name in names:
                items[name].append((i,matrix))
        for child in node.get('children', []):
            visit(child, matrix, names)

    for i in g['scenes'][g.get('scene',0)]['nodes']:
        visit(i, IDENTITY, [])
    return items


def vertices(g, f, base, length, node):
    mesh = g['meshes'][node['mesh']]
    if 'skin' in node or 'EXT_mesh_gpu_instancing' in node.get('extensions',{}):
        raise ValueError('Bake skin or instances first')
    for primitive in mesh['primitives']:
        if primitive.get('targets') or 'KHR_draco_mesh_compression' in primitive.get('extensions',{}):
            raise ValueError('Bake morphs and use an uncompressed verification copy')
        a = g['accessors'][primitive['attributes']['POSITION']]
        if 'sparse' in a or a['componentType'] != 5126 or a['type']!='VEC3':
            raise ValueError('Use ordinary FLOAT VEC3 positions')
        view = g['bufferViews'][a['bufferView']]
        if view.get('extensions') or view['buffer']!=0:
            raise ValueError('Use uncompressed embedded geometry')
        stride = view.get('byteStride',12)
        off = a.get('byteOffset',0)
        start = view.get('byteOffset',0)
        size = (a['count']-1)*stride+12
        if min(start,off)<0 or not 12<=stride<=252 or size<12 or off+size>view['byteLength'] or start+off+size>length:
            raise ValueError('Invalid position range')
        f.seek(base+start+off)
        data = f.read(size)
        for k in range(0,size,stride):
            yield struct.unpack_from('<fff', data, k)


def finite(v):
    if type(v) not in (int,float) or not math.isfinite(v):
        raise ValueError(f'Expected a finite number, got {v!r}')
    return v


def report(glb, checks):
    g, base, length = read(glb)
    items = tree(g)
    if not isinstance(checks, list) or not checks:
        raise ValueError('Provide a nonempty checks list')
    results = []
    with glb.open('rb') as f:
        for c in checks:
            valid = {'id','from','to','nodes','source','width_m','center_m','tolerance_m',
                     'gap_to','min_gap_m','fraction','allow_overhang'}
            if set(c)-valid:
                raise ValueError('Unknown fields '+str(sorted(set(c)-valid)))
            label = c['id']
            if not isinstance(label,str) or not label or any(r['id']==label for r in results):
                raise ValueError('Use unique text check IDs')
            if not isinstance(c['source'],str) or not c['source'].strip():
                raise ValueError('State the source of the expected measurements')
            if 'tolerance_m' in c and 'width_m' not in c and 'center_m' not in c:
                raise ValueError('tolerance_m requires width_m or center_m')
            if 'width_m' in c and finite(c['width_m']) < 0:
                raise ValueError('Negative width')
            origin, end = c['from'], c['to']
            if len(origin)!=3 or len(end)!=3:
                raise ValueError('Use three coordinates for each endpoint')
            delta = [finite(b)-finite(a) for a,b in zip(origin,end)]
            span = math.hypot(*delta)
            if span < 1e-6:
                raise ValueError('Reference span is zero')
            ux,uy,uz = [v/span for v in delta]
            shift = sum(v*p for v,p in zip((ux,uy,uz),origin))

            def project(names):
                lo,hi = math.inf,-math.inf
                if not isinstance(names,list) or not names:
                    raise ValueError('Provide a list of node names')
                used = set()
                for name in names:
                    if not items.get(name):
                        raise ValueError('No mesh under '+str(name))
                    for i,m in items[name]:
                        if i in used:
                            continue
                        used.add(i)
                        # glTF coordinates are (plan X, height Z, -plan Y).
                        dx,dy,dz,t = [ux*m[k] + uz*m[k+1] - uy*m[k+2] for k in (0,4,8,12)]
                        for x,y,z in vertices(g,f,base,length,g['nodes'][i]):
                            s = finite(x*dx+y*dy+z*dz+t-shift)
                            lo,hi = min(lo,s),max(hi,s)
                if lo>hi:
                    raise ValueError('Empty mesh selection')
                return lo,hi

            lo,hi = project(c['nodes'])
            failures = []
            numeric = dict(span_m=span, start_m=lo, end_m=hi, margin_end_m=span-hi,
                           width_m=hi-lo, center_m=(lo+hi)/2, fraction=(hi-lo)/span)
            if type(c.get('allow_overhang',False)) != bool:
                raise ValueError('allow_overhang must be boolean')
            if not c.get('allow_overhang') and (lo < -1e-5 or hi > span+1e-5):
                failures.append('outside reference')
            for k in ('width_m','center_m'):
                if k in c:
                    tol = finite(c['tolerance_m'])
                    if tol < 0:
                        raise ValueError('Negative tolerance')
                    if abs(numeric[k]-finite(c[k])) > tol+1e-6:
                        failures.append(k)
            if 'fraction' in c:
                low,high = map(finite,c['fraction'])
                if low < 0 or low > high:
                    raise ValueError('Use a nonnegative ordered fraction range')
                if not low-1e-6 <= numeric['fraction'] <= high+1e-6:
                    failures.append('fraction')
            if 'gap_to' in c:
                near,_ = project(c['gap_to'])
                numeric['gap_m'] = near-hi
                if numeric['gap_m'] < finite(c.get('min_gap_m',0))-1e-6:
                    failures.append('gap_m')
            elif 'min_gap_m' in c:
                raise ValueError('min_gap_m requires gap_to')
            results.append({'id':label,'source':c['source'],
                            **{k:round(v,6) for k,v in numeric.items()},'failures':failures})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb', type=Path)
    parser.add_argument('spec',type=Path,nargs='?',help='JSON file containing checks')
    parser.add_argument('--list',action='store_true',help='List measurable node names')
    args = parser.parse_args()
    try:
        if args.list:
            print(json.dumps([k for k,v in tree(read(args.glb)[0]).items() if v],indent=2))
            return 0
        if not args.spec:
            parser.error('Provide checks or --list')
        checks = json.loads(args.spec.read_text('utf-8-sig'))['checks']
        results = report(args.glb,checks)
        print(json.dumps(results,indent=2,allow_nan=False))
        return int(any(r['failures'] for r in results))
    except (OSError,ValueError,TypeError,KeyError,IndexError,struct.error,OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    sys.exit(main())
