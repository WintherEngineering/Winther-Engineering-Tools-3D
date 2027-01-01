"""Small engineering tools. Python 3.10+, standard library only."""
import argparse
import math
import struct
import zipfile
from collections import Counter
from pathlib import Path


def positive(*values):
    if not all(math.isfinite(x) and x > 0 for x in values):
        raise ValueError("Use finite, positive values")


def spacer(outer, bore, height):
    positive(outer, bore, height)
    if bore >= outer:
        raise ValueError("Bore must be smaller than outer diameter")
    vertices, faces = [], []
    n = 128
    for i in range(n):
        angle = math.tau * i / n
        for d, z in [(outer, 0), (outer, height), (bore, height), (bore, 0)]:
            vertices.append((d/2*math.cos(angle), d/2*math.sin(angle), z))
        for j in range(4):
            k = (j+1) % 4
            a, b = 4*i, 4*((i+1) % n)
            faces.extend([(a+j, b+j, b+k), (a+j, b+k, a+k)])
    return vertices, faces


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def check(vertices, faces):
    edges = Counter()
    volume = 0
    for i, j, k in faces:
        a, b, c = vertices[i], vertices[j], vertices[k]
        edges.update([(i,j), (j,k), (k,i)])
        volume += sum(x*y for x,y in zip(a, cross(b,c))) / 6
    positive(volume)
    if any(n != 1 or edges[b,a] != 1 for (a,b), n in edges.items()):
        raise ValueError("Open, non-manifold or inconsistently oriented edges")
    return volume


def export(path, vertices, faces):
    check(vertices, faces)
    if path.suffix.lower() == ".stl":
        with path.open("xb") as f:
            f.write(struct.pack("<80sI", b"Winther mm", len(faces)))
            for i,j,k in faces:
                a,b,c = vertices[i],vertices[j],vertices[k]
                normal = cross([x-y for x,y in zip(b,a)], [x-y for x,y in zip(c,a)])
                length = math.hypot(*normal)
                f.write(struct.pack("<12fH", *(x/length for x in normal), *a,*b,*c,0))
        return
    if path.suffix.lower() != ".3mf":
        raise ValueError("Choose .stl or .3mf")
    points = ''.join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x,y,z in vertices)
    tris = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in faces)
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>""")
        z.writestr("_rels/.rels", """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rel1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/></Relationships>""")
        z.writestr("3D/3dmodel.model", f"""<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<resources><object id="1" type="model"><mesh><vertices>{points}</vertices>
<triangles>{tris}</triangles></mesh></object></resources><build><item objectid="1"/></build></model>""")


def filament(metres, diameter, density, price):
    positive(metres, diameter, density)
    if not math.isfinite(price) or price < 0:
        raise ValueError("Invalid price")
    grams = metres * math.pi * (diameter/2)**2 * density
    return grams, grams*price/1000


def heat(kw, delta):
    positive(kw, delta)
    return 60*kw/(4.18*delta)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    for name, fields in [("spacer", "outer_mm bore_mm height_mm"),
                         ("filament", "metres diameter_mm density_g_cm3 dkk_kg"),
                         ("water", "kW delta_K")]:
        p = commands.add_parser(name)
        for field in fields.split():
            p.add_argument(field, type=float)
        if name == "spacer":
            p.add_argument("output", type=Path)
    args = cli.parse_args()
    try:
        if args.action == "spacer":
            mesh = spacer(args.outer_mm, args.bore_mm, args.height_mm)
            export(args.output, *mesh)
            print(f"{args.output} | solid volume {check(*mesh)/1000:.3f} cm³")
        elif args.action == "water":
            print(f"Approx. water flow {heat(args.kW, args.delta_K):.2f} L/min")
        else:
            g, cost = filament(args.metres, args.diameter_mm, args.density_g_cm3, args.dkk_kg)
            print(f"{g:.2f} g | {cost:.2f} DKK")
    except (ValueError, OSError, OverflowError) as error:
        cli.error(str(error))
