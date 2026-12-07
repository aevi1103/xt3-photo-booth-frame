"""Vintage photobooth case for a Fujifilm X-T3 on a tripod + iPad Pro (landscape).

The "skeleton" is the camera on an Arca plate + ball head + tripod column; the case goes
around it and hangs from the camera's hot shoe.
- Camera: with its plate on, slides in through the open back onto a cold-shoe foot under
  the ceiling; the lens pokes out the front hole.
- Tripod: a 61 x 87 mm opening through the floor and the camera shelf, open to the back,
  lets the ball-head clamp come up to the camera plate. Clamp knob reached from the back.
- iPad: slides in from the right (+X), USB-C port first. A bottom ledge and end stopper tabs
  hold it; a 30 mm pocket past the stopper leaves room for the plug, reached from the open
  back through a cut-out in the support wall.
- Wiring: open back, a 30 mm bay under the iPad and the space behind it for hub + Cam Link.

Coordinates: front wall inner face y=0 (lens points -Y), floor inner face z=0, back open.
Lens axis, shoe and tripod-socket positions on the body are estimates -- measure and edit.
Printed in 4 shell pieces (Bambu Lab X2D, fits even in dual-nozzle mode) joined with 1.75 mm filament pins + glue.
"""

import build123d as bd
from cad import model
from cad.build123d import animation

ALLOW = 2.0  # total clearance added to each measured size

# --- iPad Pro, measured 11 x 8.5 in x 6.44 mm ---
IPAD_REAL_W, IPAD_REAL_H, IPAD_REAL_T = 11 * 25.4, 8.5 * 25.4, 6.44
IPAD_W, IPAD_H, IPAD_T = IPAD_REAL_W + ALLOW, IPAD_REAL_H + ALLOW, IPAD_REAL_T + 1.0  # slot
SCREEN_W, SCREEN_H = IPAD_W - 17, IPAD_H - 16  # front window; ~8 mm lip holds the iPad
POCKET = 30.0  # USB-C plug room past the stopper

# --- camera: width and depth measured (132, 48), height is Fujifilm's 92.8 ---
CAM_W, CAM_H, CAM_D = 132.0 + ALLOW, 92.8, 48.0 + ALLOW
LENS_X_OFF, LENS_Z = 0.0, 41.0  # lens axis relative to body centre / bottom
LENS_LEN = 46.0  # XF 35 mm f/2 barrel, mount to front
SOCKET_Y = 24.0  # tripod socket behind the camera's front face (on the lens axis)
SHOE_Y0, SHOE_LEN = 14.0, 18.0  # hot shoe front stop from camera front, slot length
SHOE_TOP_BELOW = 1.0  # foot top below camera top (under the shoe rails)
LENS_HOLE = 59.0 + 2 * ALLOW  # measured lens 59 mm

# --- tripod opening (measured clamp footprint) ---
TRIPOD_W, TRIPOD_D = 61.0, 87.0  # floor opening (filled by the column brace)
PLATE_W = 38.9  # Arca plate under the camera, measured
CLAMP_GAP = 5.26  # camera bottom to top of the Arca clamp, measured
CLAMP_W, CLAMP_SPAN = 50.0, 87.5  # clamp body (estimate); clamp + knob end to end, knob on the grip (-X) side, measured
PLATE_SLOT = PLATE_W + 2 * 0.5  # slot in the camera shelf the plate slides along
SHELF_T = CLAMP_GAP - 0.26  # shelf fills the camera-to-clamp gap and rests on the clamp
COLUMN_D = 24.69  # tripod centre column, measured with calipers
BRACE_H = 11.0  # column brace flange on the floor; + 4 mm floor = 15 mm pin
BRACE_FIT = 0.4  # radial clearance on the column

# --- case ---
T = 4.0
TOP_GAP = 8.0
CORNER_R = 20.0
SUPPORT = 3.0  # wall behind the iPad
BAY = 30.0  # wiring bay under the iPad (max ~32 so the bottom print pieces stay <= 256 mm)
IW = IPAD_W + POCKET
BEHIND_IPAD = IPAD_T + SUPPORT
D_IN = BEHIND_IPAD + 1.5 + TRIPOD_D  # tripod opening runs from behind the iPad to the open back
SHELF_Z = BAY + IPAD_H + 2  # bottom of the camera shelf (also the horizontal print seam)
CAM_Z = SHELF_Z + SHELF_T  # camera bottom
CEIL = CAM_Z + CAM_H + TOP_GAP
IPAD_X0 = -IW / 2 + POCKET  # stopper face; iPad runs from here to the +X wall
XC = IPAD_X0 + IPAD_W / 2  # screen, lens and tripod centre
X_CAM = XC - LENS_X_OFF  # camera body centre
TRIPOD_Y0 = D_IN - TRIPOD_D
CAM_Y0 = TRIPOD_Y0 + TRIPOD_D / 2 - SOCKET_Y  # camera front face, socket over the opening centre
AXIS_Y = CAM_Y0 + SOCKET_Y  # tripod screw / column axis (x = XC)
LENS_ZA = CAM_Z + LENS_Z
SCREEN_ZC = BAY + IPAD_H / 2
RING_OD = LENS_HOLE + 28
PORT_Z = BAY + IPAD_H / 2
# 'LOOK HERE' sign: its own print, pinned onto the roof (25 mm letters make it too wide to share a shell piece)
CREST_W, CREST_H, SIGN_D = 230.0, 48.0, 10.0
SIGN_Y0 = -T + 3  # sign front, just behind the roof's 3 mm front fillet
TEXT_H = 25.0  # letter height, L to E
TEXT_SIZE = 33.8  # font size giving TEXT_H in bold sans (asserted in look_here)
SEAM_X = XC - 80  # vertical print seam, left of the lens ring and tripod opening

# Bambu Lab X2D: 256x256x260 single nozzle, 235.5x256x256 when printing with both nozzles
BED = (235.5, 256.0, 256.0)
WOOD, WHITE = "#7a4b2a", "#f4f1ea"


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def on_front(sk, y):
    """Place a 2D sketch on the front plane at depth y (sketch y -> world z)."""
    return bd.Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * sk


def cyl_y(x, z, r, y0, y1):
    return bd.Pos(x, y0, z) * bd.Rot(-90, 0, 0) * bd.Cylinder(r, y1 - y0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def shell_body():
    ow, oh = IW + 2 * T, CEIL + 2 * T
    outer = box(-ow / 2, ow / 2, -T, D_IN, -T, CEIL + T)
    outer = bd.fillet(outer.edges().filter_by(bd.Axis.Y), CORNER_R)
    outer = bd.fillet(outer.faces().sort_by(bd.Axis.Y)[0].edges(), 3)
    body = outer - box(-IW / 2, IW / 2, 0, D_IN + 1, 0, CEIL)  # open back

    # camera shelf, with a cable hole on the +X side
    body += box(-IW / 2, IW / 2, 0, D_IN, SHELF_Z, CAM_Z)
    body -= box(X_CAM + CAM_W / 2 + 8, IW / 2 - 3, 15, D_IN - 8, SHELF_Z - 1, CAM_Z + 1)

    # iPad: bottom ledge, support wall, end stopper tabs, side entry slot
    body += box(-IW / 2, IW / 2, 0, BEHIND_IPAD, BAY - 3, BAY)
    body += box(-IW / 2, IW / 2, IPAD_T, BEHIND_IPAD, BAY - 3, SHELF_Z)
    for z0, z1 in ((BAY, BAY + 30), (BAY + IPAD_H - 30, BAY + IPAD_H)):
        body += box(IPAD_X0 - 3, IPAD_X0, 0, IPAD_T, z0, z1)
    body -= box(-IW / 2 - 1, IPAD_X0 + 8, IPAD_T - 1, BEHIND_IPAD + 1, PORT_Z - 40, PORT_Z + 40)  # plug access
    body -= box(IW / 2 - 1, IW / 2 + T + 1, 0, IPAD_T, BAY, BAY + IPAD_H)

    # tripod opening through floor and shelf, open to the back
    body -= box(XC - TRIPOD_W / 2, XC + TRIPOD_W / 2, TRIPOD_Y0, D_IN + 1, -T - 1, 1)  # floor: column brace goes here
    body -= box(XC - PLATE_SLOT / 2, XC + PLATE_SLOT / 2, TRIPOD_Y0, D_IN + 1, SHELF_Z - 1, CAM_Z + 1)  # plate slot

    # screen window with a stepped bezel
    body -= bd.extrude(on_front(bd.Pos(XC, SCREEN_ZC) * bd.RectangleRounded(SCREEN_W, SCREEN_H, 6), 1), T + 2)
    body -= bd.extrude(on_front(bd.Pos(XC, SCREEN_ZC) * bd.RectangleRounded(SCREEN_W + 6, SCREEN_H + 6, 8), -T + 1.2), 2)

    # lens hole + seat for the ring
    body -= cyl_y(XC, LENS_ZA, LENS_HOLE / 2, -T - 1, 5)
    body -= cyl_y(XC, LENS_ZA, RING_OD / 2 + 0.3, -T - 1, -T + 1.5)

    # vintage panel line around the front face
    edge = bd.RectangleRounded(ow - 20, oh - 20, CORNER_R - 8)
    body -= bd.extrude(on_front(bd.Pos(0, CEIL / 2) * (edge - bd.offset(edge, -1.5)), -T + 0.8), 2)

    # cold-shoe foot under the ceiling
    foot_top = CAM_Z + CAM_H - SHOE_TOP_BELOW
    fy = CAM_Y0 + SHOE_Y0
    foot = box(XC - 9.2, XC + 9.2, fy, fy + SHOE_LEN, foot_top - 1.8, foot_top)
    foot = bd.chamfer(foot.edges().filter_by(bd.Axis.X).group_by(bd.Axis.Y)[-1], 0.6)
    body += foot + box(XC - 5, XC + 5, fy + 1, fy + SHOE_LEN - 1, foot_top - 0.2, CEIL + 0.5)

    return body


def crest_plane():
    return bd.Plane(origin=(XC, SIGN_Y0, CEIL + T), x_dir=(1, 0, 0), z_dir=(0, -1, 0))


def crest():
    """Arched marquee sitting on the roof, pinned down; the lettering (look_here) prints on it in white."""
    pl = crest_plane()
    outline = (bd.Rectangle(CREST_W, CREST_H - 9, align=(bd.Align.CENTER, bd.Align.MIN))
               + bd.Pos(0, CREST_H - 9) * bd.Ellipse(CREST_W / 2, 9)).clean()
    plate = bd.extrude(pl * outline, -SIGN_D)
    rim = bd.extrude(pl * (outline - bd.offset(outline, -2.5)), 1.0)
    sign = plate + rim - [h for h, (_, _, g) in zip(pin_holes(), pin_sites()) if g == "sign"]
    sign.label, sign.color = "sign", WOOD
    return sign


TEXT_RAISE = 1.6
TEXT_ZC = (CREST_H - 9) / 2  # letter centre above the sign's bottom edge


def look_here_text():
    """The words alone (no arrows), as on the sign."""
    return bd.extrude(crest_plane() * (bd.Pos(0, TEXT_ZC) * bd.Text("LOOK HERE", TEXT_SIZE, font_style=bd.FontStyle.BOLD)), TEXT_RAISE)


def look_here():
    """'LOOK HERE', 25 mm tall, raised 1.6 mm off the sign face; printed in white."""
    t = look_here_text()
    assert abs(t.bounding_box().size.Z - TEXT_H) < 0.3, f"letters {t.bounding_box().size.Z:.2f} mm, want {TEXT_H}"
    t.label, t.color = "look_here", WHITE
    return t


def pin_sites():
    """(axis, centre, group) of every pin across the two print seams; 8 mm each side of the seam."""
    ow = IW + 2 * T
    sites = []
    for y in (10, D_IN / 2, D_IN - 10):  # vertical seam: floor, ceiling, shelf
        sites += [("x", (SEAM_X, y, -T / 2)), ("x", (SEAM_X, y, CEIL + T / 2)), ("x", (SEAM_X, y, SHELF_Z + SHELF_T / 2))]
    for z in (BAY - 1.5, BAY + 60, BAY + 120, BAY + 180):  # ledge + support wall
        sites += [("x", (SEAM_X, IPAD_T + SUPPORT / 2, z))]
    sites += [("x", (SEAM_X, -T / 2, CEIL - 4)), ("x", (SEAM_X, -T / 2, BAY / 2))]  # front wall above lens, below window
    for x in (-125, -90, 60, 120):  # horizontal seam: front wall, clear of the vertical seam
        sites += [("z", (x, -T / 2, SHELF_Z))]
    for y in (20, D_IN / 2, D_IN - 15):  # side walls
        sites += [("z", (-ow / 2 + T / 2, y, SHELF_Z)), ("z", (ow / 2 - T / 2, y, SHELF_Z))]
    group = lambda ax, c: "level" if ax == "z" else ("top" if c[2] > SHELF_Z else "bottom")
    sign = [("z", (XC + dx, SIGN_Y0 + SIGN_D / 2, CEIL + T), "sign") for dx in (-95, 0, 95)]  # sign onto roof
    # column brace flanges onto the floor, 2 per half; through flange + floor (z -4..11)
    brace = [("z", (XC + sx * (TRIPOD_W / 2 + 5), y, (BRACE_H - T) / 2), "brace") for sx in (-1, 1) for y in (25, 85)]
    return [(ax, c, group(ax, c)) for ax, c in sites] + sign + brace


def along(axis, centre, solid):
    """Place a Z-axis solid centred at `centre`, turned onto `axis`."""
    return bd.Pos(*centre) * (bd.Rot(0, 90, 0) if axis == "x" else bd.Rot(0, 0, 0)) * solid


def pin_holes():
    """2.0 mm holes, 16 mm long, for 1.75 mm filament or the printed pins."""
    return [along(ax, c, bd.Cylinder(1.0, 16)) for ax, c, _ in pin_sites()]


def column_brace():
    """U-shaped collar glued and pinned into the floor opening; its slot opens to the back.

    With the case assembled, camera and tripod slide in together from the back: the camera onto the
    shoe foot, the centre column into this slot. The slot's closed front and sides stop the case
    rocking forward or sideways on the camera (the booth is front-heavy, so it always leans on the
    front of the slot). The weight still rides on the camera.
    """
    w2, r = TRIPOD_W / 2, COLUMN_D / 2 + BRACE_FIT
    plug = box(XC - w2 + 0.25, XC + w2 - 0.25, TRIPOD_Y0 + 0.25, D_IN, -T, 0)  # fills the opening
    flange = box(XC - w2 - 10, XC + w2 + 10, TRIPOD_Y0 - 10, D_IN, 0, BRACE_H)  # glued onto the floor
    slot = bd.Pos(XC, AXIS_Y, 0) * bd.Cylinder(r, 100) + box(XC - r, XC + r, AXIS_Y, D_IN + 1, -50, 50)
    flare = bd.extrude(bd.Polygon((XC - r, D_IN - 8), (XC + r, D_IN - 8), (XC + r + 5, D_IN + 0.01), (XC - r - 5, D_IN + 0.01), align=None), 50, both=True)
    b = plug + flange - slot - flare
    b -= [h for h, (_, _, g) in zip(pin_holes(), pin_sites()) if g == "brace"]
    b.label, b.color = "column_brace", WOOD
    return b


def shell():
    s = shell_body() - pin_holes()
    s.label = "shell"
    s.color = WOOD
    return s


def lens_ring():
    r = cyl_y(XC, LENS_ZA, RING_OD / 2, -T - 7, -T + 1.5) - cyl_y(XC, LENS_ZA, LENS_HOLE / 2 + 1, -T - 8, 0)
    r = bd.fillet(r.edges().filter_by(bd.GeomType.CIRCLE).group_by(bd.Axis.Y)[0], 2.5)
    r.label = "lens_ring"
    r.color = WHITE
    return r


def camera_ghost():
    cam = box(X_CAM - (CAM_W - ALLOW) / 2, X_CAM + (CAM_W - ALLOW) / 2, CAM_Y0, CAM_Y0 + CAM_D - ALLOW, CAM_Z, CAM_Z + CAM_H)
    return cam + cyl_y(XC, LENS_ZA, 59 / 2, CAM_Y0 - LENS_LEN, CAM_Y0)


def tripod_ghost():
    """Arca plate, clamp with knob, ball head, column -- rough envelope of the skeleton."""
    sy = AXIS_Y
    cz = CAM_Z - CLAMP_GAP  # clamp top
    plate = box(XC - PLATE_W / 2, XC + PLATE_W / 2, sy - 30, sy + 30, cz - 5, CAM_Z)
    clamp = box(XC - CLAMP_W / 2, XC + CLAMP_W / 2, sy - 25, sy + 25, cz - 22, cz)
    kx = XC + CLAMP_W / 2 - CLAMP_SPAN  # knob end, grip side
    knob = bd.Pos(kx, sy, cz - 9) * bd.Rot(0, 90, 0) * bd.Cylinder(9, XC - CLAMP_W / 2 - kx, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    head = bd.Pos(XC, sy, cz - 22) * bd.Cylinder(23, 75, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    column = bd.Pos(XC, sy, CAM_Z - 107) * bd.Cylinder(COLUMN_D / 2, 400, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
    return plate + clamp + knob + head + column


def ipad_ghost(t=IPAD_REAL_T):
    return box(IPAD_X0, IPAD_X0 + IPAD_REAL_W, 0.5, 0.5 + t, BAY, BAY + IPAD_REAL_H)


def ghosts():
    out = []
    for s, name, col in ((camera_ghost(), "xt3", "#222222"), (tripod_ghost(), "tripod", "#111111"), (ipad_ghost(), "ipad", "#1d2a44")):
        s.label, s.color = name, col
        out.append(s)
    return out


PIN_D, PIN_L, PIN_COUNT = 1.85, 15.0, 36  # for the 2.0 mm pin holes; 32 needed + spares


def pin_part():
    """One printed pin along +X, a 0.15 mm flat underneath so it sits on the bed."""
    sec = bd.Circle(PIN_D / 2) - bd.Pos(0, -PIN_D / 2) * bd.Rectangle(PIN_D, 0.3)
    return bd.extrude(bd.Plane.YZ * sec, PIN_L)


def pins():
    """Alignment pins lying flat on the plate."""
    pin = pin_part()
    cols = 6
    out = [bd.Pos((k % cols) * (PIN_L + 4), (k // cols) * 5, PIN_D / 2 - 0.15) * pin for k in range(PIN_COUNT)]
    c = bd.Compound(out)
    c.label = "pins"
    c.color = WOOD
    return c


QUADRANTS = {
    "bottom_left": (-500, SEAM_X, -500, SHELF_Z),
    "bottom_right": (SEAM_X, 500, -500, SHELF_Z),
    "top_left": (-500, SEAM_X, SHELF_Z, 500),
    "top_right": (SEAM_X, 500, SHELF_Z, 500),
}


def shell_piece(name):
    x0, x1, z0, z1 = QUADRANTS[name]
    p = shell() & box(x0, x1, -100, 200, z0, z1)
    if isinstance(p, bd.ShapeList):
        p = bd.Compound(p)
    bb = p.bounding_box().size
    assert all(d <= lim for d, lim in zip(sorted((bb.X, bb.Y, bb.Z)), sorted(BED))), f"{name} {bb} does not fit the X2D {BED}"
    p.label = f"shell_{name}"
    p.color = WOOD
    return p


@model
def booth_shell():
    return shell()


@model
def booth_lens_ring():
    return lens_ring()


@model
def booth_assembly():
    a = bd.Compound(children=[shell(), crest(), look_here(), lens_ring(), column_brace(), *ghosts()])
    a.label = "booth"
    return a


# assembly order: (part, start offset mm, start s, end s)
GUIDE_LEN = 16.0
# part -> translation keys (time s, offset from as built); the guide reads as the glue steps
TOP_UP = (0, 0, 260)
GUIDE = {
    "shell_bottom_left": [(0, (0, 0, 0))],
    "pins_bottom": [(0, (90, 0, 0)), (0.5, (90, 0, 0)), (1.5, (0, 0, 0))],
    "shell_bottom_right": [(0, (170, 0, 0)), (1.5, (170, 0, 0)), (2.5, (0, 0, 0))],
    "shell_top_left": [(0, TOP_UP), (6.0, TOP_UP), (7.0, (0, 0, 0))],
    "pins_top": [(0, (90, 0, 260)), (2.5, (90, 0, 260)), (3.5, TOP_UP), (6.0, TOP_UP), (7.0, (0, 0, 0))],
    "shell_top_right": [(0, (170, 0, 260)), (3.5, (170, 0, 260)), (4.5, TOP_UP), (6.0, TOP_UP), (7.0, (0, 0, 0))],
    "pins_level": [(0, (0, 0, 120)), (4.8, (0, 0, 120)), (5.8, (0, 0, 0))],
    "pins_sign": [(0, (0, 0, 380)), (7.0, (0, 0, 380)), (7.8, (0, 0, 0))],
    "sign": [(0, (0, 0, 450)), (7.8, (0, 0, 450)), (8.8, (0, 0, 0))],
    "look_here": [(0, (0, 0, 450)), (7.8, (0, 0, 450)), (8.8, (0, 0, 0))],
    "lens_ring": [(0, (0, -150, 0)), (9.0, (0, -150, 0)), (10.0, (0, 0, 0))],
    "column_brace": [(0, (0, 150, 0)), (10.2, (0, 150, 0)), (11.0, (0, 0, 0))],
    "pins_brace": [(0, (0, 0, 60)), (11.0, (0, 0, 60)), (11.6, (0, 0, 0))],
    "tripod": [(0, (0, 0, -350)), (12.0, (0, 0, -350)), (13.0, (0, 250, 0)), (15.0, (0, 0, 0))],
    "xt3": [(0, (0, 250, 0)), (13.0, (0, 250, 0)), (15.0, (0, 0, 0))],  # camera + tripod slide in together
    "ipad": [(0, (400, 0, 0)), (15.5, (400, 0, 0)), (17.0, (0, 0, 0))],
}


@model
def booth_assembly_guide():
    """Assembly guide with alignment pins; the animation plays in the exported GLB.

    1 pins into bottom-left, 2 bottom-right on, 3 pins into top-left, 4 top-right on,
    5 pins into the bottom's top edge, 6 top lowers on, 7 pins into the roof, 8 sign on,
    9 lens ring, 10 column brace glued + pinned into the floor, 11 camera and tripod slide in
    together from the back (column into the brace slot), 12 iPad.
    """
    parts = {f"shell_{q}": shell_piece(q) for q in QUADRANTS}
    pin = bd.Cylinder(PIN_D / 2, PIN_L)
    for grp in ("bottom", "top", "level", "sign", "brace"):
        group = []
        for k, (ax, c, g) in enumerate(pin_sites()):
            if g == grp:
                p = along(ax, c, pin)
                p.label, p.color = f"pin{k}", "#e8c04a"
                group.append(p)
        parts[f"pins_{grp}"] = bd.Compound(children=group)
    parts["sign"] = crest()
    parts["look_here"] = look_here()
    parts["lens_ring"] = lens_ring()
    parts["column_brace"] = column_brace()
    for g in ghosts():
        parts[g.label] = g
    for name, shp in parts.items():
        shp.label = name
    a = bd.Compound(children=list(parts.values()))
    a.label = "booth_guide"
    anim = animation(a, "assemble", duration=18.0)
    for name, keys in GUIDE.items():
        if len(keys) > 1:
            anim.channel(name, path="translation", keys=keys, interpolation="LINEAR")
    return a


@model
def print_sign():
    s = bd.Compound(children=[crest(), look_here()])
    s.label = "sign"
    return s


@model
def print_column_brace():
    return column_brace()


@model
def print_look_here():
    return look_here()


@model
def print_pins():
    return pins()


@model
def print_shell_bottom_left():
    return shell_piece("bottom_left")


@model
def print_shell_bottom_right():
    return shell_piece("bottom_right")


@model
def print_shell_top_left():
    return shell_piece("top_left")


@model
def print_shell_top_right():
    return shell_piece("top_right")


if __name__ == "__main__":
    booth_shell()
    booth_lens_ring()
    booth_assembly()
    print_shell_bottom_left()
    print_shell_bottom_right()
    print_shell_top_left()
    print_shell_top_right()
    booth_assembly_guide()
    print_pins()
    print_sign()
    print_column_brace()
    print_look_here()
