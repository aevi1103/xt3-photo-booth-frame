"""Write exports/3MF/booth_all_plates.3mf: a Bambu Studio project, one part per plate (the top middle piece carries
the white lens inlay, printed from the AMS); shell pieces front face down.

Run: cad run src/export_plates.py
"""

import json
import math
import sys
import uuid
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build123d as bd  # noqa: E402
import xt3_booth_case as m  # noqa: E402

BED = 256.0  # X2D plate
GAP = 1 / 5  # Bambu Studio lays plates out with a gap of 1/5 plate width
OUT = Path(__file__).resolve().parent.parent / "exports/3MF/booth_all_plates.3mf"

DUAL = (235.5, 256.0, 256.0)  # X2D volume with both nozzles (X, Y, Z)
OVERHANG = math.cos(math.radians(45))  # faces steeper than 45 deg past vertical need support

BROWN, WHITE = 1, 2  # filament slots
# (plate name, [(object name, parts [(name, shape as built, filament)])]); each object is turned,
# by its first part, to the orientation needing least support -- except shell pieces, which all
# print front face down so the whole front has the bed's texture. A plate's later objects line up
# in front of (-Y) its first.
SHELL = [
    (f"Shell {q.replace('_', ' ')} (front down)" + (" + white lens inlay" if q == "top_middle" else ""),
     [(f"shell_{q}", (lambda q=q: [(f"shell_{q}", m.shell_piece(q), BROWN)] + ([("lens_inlay", m.lens_inlay(), WHITE)] if q == "top_middle" else [])))])
    for q in m.PIECES
]
PLATES = SHELL + [
    ("LOOK HERE sign (2 colours)", [("sign", lambda: [("sign", m.crest(), BROWN), ("look_here", m.look_here(), WHITE)])]),
    ("Column brace", [("column_brace", lambda: [("column_brace", m.column_brace(), BROWN)])]),
    ("Alignment pins", [("pins", lambda: [("pins", m.pins(), BROWN)])]),
]
ROW_GAP = 6.0  # between objects sharing a plate

FACE_DOWN = {  # which side of the part goes on the bed (dict order breaks ties)
    "bottom": bd.Rot(0, 0, 0),
    "top": bd.Rot(180, 0, 0),
    "back": bd.Rot(-90, 0, 0),  # z' = -y: +Y (open back / ring's flat back) down; listed first so it wins ties
    "front": bd.Rot(90, 0, 0),
    "left": bd.Rot(0, -90, 0),
    "right": bd.Rot(0, 90, 0),
}


def support_area(shape):
    """Area (mm2) of downward faces steeper than 45 deg that are not on the bed."""
    verts, tris = shape.tessellate(0.1, 0.5)
    z0 = shape.bounding_box().min.Z
    area = signed_vol = 0.0
    faces = []
    for a, b, c in tris:
        p, q, r = verts[a], verts[b], verts[c]
        n = (q - p).cross(r - p)
        signed_vol += p.dot(q.cross(r)) / 6
        faces.append((n, min(p.Z, q.Z, r.Z)))
    flip = -1 if signed_vol < 0 else 1  # make normals point outward
    for n, zmin in faces:
        ln = n.length
        if ln and flip * n.Z / ln < -OVERHANG and zmin > z0 + 0.3:
            area += ln / 2
    return area


def fits(bb):
    x, y, z = bb.size.X, bb.size.Y, bb.size.Z
    return z <= DUAL[2] and ((x <= DUAL[0] and y <= DUAL[1]) or (y <= DUAL[0] and x <= DUAL[1]))


def orient(name, shape):
    """The rotation putting `shape` on the bed with least support, and that support area."""
    scores = {}
    sides = {"front": FACE_DOWN["front"]} if name.startswith("shell_") else FACE_DOWN
    for side, rot in sides.items():
        turned = rot * shape
        if fits(turned.bounding_box()):
            scores[side] = (support_area(turned), rot)
    side = min(scores, key=lambda k: scores[k][0])
    print(f"  {name}: " + ", ".join(f"{k} {v[0]:.0f}" for k, v in sorted(scores.items(), key=lambda kv: kv[1][0])) + " mm2")
    rot = scores[side][1]
    if (rot * shape).bounding_box().size.X > DUAL[0]:
        rot = bd.Rot(0, 0, 90) * rot
    return side, scores[side][0], rot


def lay_out(objs):
    """Turn each (name, parts) and line them up along -Y; returns [(name, side, area, parts)] and the plate's bounds."""
    out = []
    for name, parts in objs:
        whole = parts[0][1] if len(parts) == 1 else parts[0][1].fuse(*[shp for _, shp, _ in parts[1:]])  # an inlay fills its pocket
        side, area, rot = orient(name, whole)
        parts = [(pn, rot * shp, fil) for pn, shp, fil in parts]
        out.append([name, side, area, parts])
    if len(out) > 1:  # sharing: long side of the first object along X, the rest in front of it
        bb = bd.Compound([shp for _, shp, _ in out[0][3]]).bounding_box()
        if bb.size.Y > bb.size.X:
            out[0][3] = [(pn, bd.Rot(0, 0, 90) * shp, fil) for pn, shp, fil in out[0][3]]
        y = bd.Compound([shp for _, shp, _ in out[0][3]]).bounding_box().min.Y - ROW_GAP
        cx = bd.Compound([shp for _, shp, _ in out[0][3]]).bounding_box().center().X
        for o in out[1:]:
            b = bd.Compound([shp for _, shp, _ in o[3]]).bounding_box()
            o[3] = [(pn, bd.Pos(cx - b.center().X, y - b.max.Y, 0) * shp, fil) for pn, shp, fil in o[3]]
            y -= b.size.Y + ROW_GAP
    bb = bd.Compound([shp for o in out for _, shp, _ in o[3]]).bounding_box()
    return out, bb


def plate_origin(i, n):
    cols = math.ceil(math.sqrt(n))
    return (i % cols) * BED * (1 + GAP), -(i // cols) * BED * (1 + GAP)


def mesh_xml(shape, dx, dy, dz):
    verts, tris = shape.tessellate(0.02, 0.2)
    # faces tessellate separately: weld coincident points so the mesh is closed
    index, welded, remap = {}, [], []
    for p in verts:
        key = (round(p.X + dx, 3), round(p.Y + dy, 3), round(p.Z + dz, 3))
        if key not in index:
            index[key] = len(welded)
            welded.append(key)
        remap.append(index[key])
    tris = [(remap[a], remap[b], remap[c]) for a, b, c in tris]
    tris = [t for t in tris if len(set(t)) == 3]
    v = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in welded)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    return f"<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>"


P_NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06"'
HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n'


def uid():
    return str(uuid.uuid4())


def main():
    files, comps, items, settings, plates = {}, [], [], [], []
    next_id = 1
    k = 0  # object counter
    for i, (plate, objs) in enumerate(PLATES):
        laid, bb = lay_out([(name, make()) for name, make in objs])
        assert bb.size.X <= DUAL[0] and bb.size.Y <= DUAL[1] and bb.size.Z <= DUAL[2], f"{plate} footprint {bb.size} too big"
        ox, oy = plate_origin(i, len(PLATES))
        dx = ox + BED / 2 - (bb.min.X + bb.max.X) / 2
        dy = oy + BED / 2 - (bb.min.Y + bb.max.Y) / 2
        instances = []
        for name, side, area, parts in laid:
            k += 1
            path = f"/3D/Objects/object_{k}.model"  # Bambu layout: meshes in their own file, wrapped by a component object
            z0 = bd.Compound([shp for _, shp, _ in parts]).bounding_box().min.Z
            meshes, components, part_cfg = [], [], []
            for pn, shp, fil in parts:
                mid, next_id = next_id, next_id + 1
                meshes.append(f'<object id="{mid}" p:UUID="{uid()}" type="model">{mesh_xml(shp, dx, dy, -z0)}</object>')
                components.append(f'<component p:path="{path}" objectid="{mid}" p:UUID="{uid()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
                part_cfg.append(
                    f'<part id="{mid}" subtype="normal_part"><metadata key="name" value="{pn}"/>'
                    f'<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{fil}"/></part>'
                )
            obj_id, next_id = next_id, next_id + 1
            files[path[1:]] = (
                f'{HEAD}<model unit="millimeter" xml:lang="en-US" {P_NS} requiredextensions="p">'
                f'<metadata name="BambuStudio:3mfVersion">1</metadata><resources>{"".join(meshes)}</resources><build/></model>'
            )
            comps.append(f'<object id="{obj_id}" p:UUID="{uid()}" type="model"><components>{"".join(components)}</components></object>')
            items.append(f'<item objectid="{obj_id}" p:UUID="{uid()}" transform="1 0 0 0 1 0 0 0 1 0 0 0" printable="1"/>')
            settings.append(
                f'<object id="{obj_id}"><metadata key="name" value="{name}"/><metadata key="extruder" value="{parts[0][2]}"/>'
                f'{"".join(part_cfg)}</object>'
            )
            instances.append(
                f'<model_instance><metadata key="object_id" value="{obj_id}"/>'
                f'<metadata key="instance_id" value="0"/><metadata key="identify_id" value="{100 + obj_id}"/></model_instance>'
            )
            print(f"plate {i + 1}: {name} {side} face down, ~{area:.0f} mm2 to support")
        plates.append(
            f'<plate><metadata key="plater_id" value="{i + 1}"/><metadata key="plater_name" value="{plate}"/>'
            f'<metadata key="locked" value="false"/>{"".join(instances)}</plate>'
        )
        print(f"plate {i + 1} '{plate}': {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm on the bed")

    files["3D/3dmodel.model"] = (
        f'{HEAD}<model unit="millimeter" xml:lang="en-US" {P_NS} requiredextensions="p">'
        '<metadata name="Application">BambuStudio-02.09.02.62</metadata>'
        '<metadata name="BambuStudio:3mfVersion">1</metadata>'
        '<metadata name="Title">XT3 vintage photobooth</metadata>'
        f'<resources>{"".join(comps)}</resources><build p:UUID="{uid()}">{"".join(items)}</build></model>'
    )
    rel = 'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"'
    files["3D/_rels/3dmodel.model.rels"] = (
        f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Target="/{p}" Id="rel-{n + 1}" {rel}/>' for n, p in enumerate(k for k in files if k.startswith("3D/Objects")))
        + "</Relationships>"
    )
    # X2D 0.4 nozzle / 0.20mm Standard / 2x Bambu PLA Basic, generated by Bambu Studio, with tree supports on
    settings_cfg = json.loads((Path(__file__).parent / "bambu/x2d_project_settings.config").read_text())
    settings_cfg.update(enable_support="1", support_type="tree(auto)", filament_colour=["#7A4B2A", "#F4F1EA"])  # 1 brown, 2 white
    files["Metadata/project_settings.config"] = json.dumps(settings_cfg, indent=4)
    files["Metadata/model_settings.config"] = f'{HEAD}<config>{"".join(settings)}{"".join(plates)}<assemble></assemble></config>'
    files["[Content_Types].xml"] = (
        f'{HEAD}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        '<Default Extension="png" ContentType="image/png"/><Default Extension="gcode" ContentType="text/x.gcode"/></Types>'
    )
    files["_rels/.rels"] = (
        f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Target="/3D/3dmodel.model" Id="rel-1" {rel}/></Relationships>'
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
