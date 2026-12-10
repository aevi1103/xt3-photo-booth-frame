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
Printed in 6 shell pieces of even height, 3 above and 3 below a seam at half height, each front face down so the whole front
has the bed's texture (Bambu Lab X2D, fits even in dual-nozzle mode). Glued; loose 3.0 mm pin holes
only align the pieces (2.4 mm octagonal printed pins in 3.0 mm holes).
"""

import copy
import functools
import math

import build123d as bd
from cad import model
from cad.build123d import animation

ALLOW = 2.0  # total clearance added to each measured size

# --- iPad Pro, measured 11 x 8.5 in x 6.44 mm ---
IPAD_REAL_W, IPAD_REAL_H, IPAD_REAL_T = 11 * 25.4, 8.5 * 25.4, 6.44
IPAD_BUMP_T = 8.67  # iPad thickness over its rear camera bump, measured
IPAD_SLOT = IPAD_BUMP_T + ALLOW  # slot front to back
IPAD_BTN_H = 8.6 * 25.4  # iPad height over its top button, measured
IPAD_W, IPAD_H, IPAD_T = IPAD_REAL_W + ALLOW, IPAD_BTN_H + ALLOW, IPAD_SLOT  # slot
IPAD_BODY_H = IPAD_REAL_H + ALLOW  # the body alone: the screen window follows it
SCREEN_W, SCREEN_H = IPAD_W - 17, IPAD_BODY_H - 16  # front window; ~8 mm lip holds the iPad
POCKET = 30.0  # USB-C plug room past the stopper

# --- camera: width and depth measured (132, 48), height is Fujifilm's 92.8 ---
CAM_W, CAM_H, CAM_D = 132.0 + ALLOW, 92.8, 48.0 + ALLOW
LENS_D = 59.26  # measured lens diameter, calipers
# camera body bottom to lens barrel bottom: 5.23 measured on the camera, + 1.65 found on the printed
# case (3.65 mm gap under the lens where the hole leaves 2.0, and too tight on top)
LENS_BOTTOM = 5.23 + (3.65 - 2.0)
LENS_X_OFF, LENS_Z = 0.0, LENS_BOTTOM + LENS_D / 2  # lens axis relative to body centre / bottom
LENS_LEN = 46.0  # XF 35 mm f/2 barrel, mount to front
SOCKET_Y = 24.0  # tripod socket behind the camera's front face (on the lens axis)
SHOE_Y0, SHOE_LEN = 14.0, 18.0  # hot shoe front stop from camera front, slot length
SHOE_BACK = 23.0  # foot sits this far behind the shoe's front stop, so the camera can slide on it
SHOE_TOP_BELOW = 1.0  # foot top below camera top (under the shoe rails)
# foot length: doubled after the first print (18 was too short), grown forward into the shoe, back end kept
FOOT_LEN = 2 * SHOE_LEN
LENS_GAP = 2.0  # clearance all round the lens in the hole
LENS2_D = 65.57  # the other (wider) lens, measured; the hole is sized for it, on the same axis
LENS_HOLE = max(LENS_D, LENS2_D) + 2 * LENS_GAP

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
BAY = 29.0  # wiring bay under the iPad
IW = IPAD_W + POCKET
BEHIND_IPAD = IPAD_T + SUPPORT
D_IN = BEHIND_IPAD + 1.5 + TRIPOD_D  # tripod opening runs from behind the iPad to the open back
SHELF_Z = BAY + IPAD_H + 2  # bottom of the camera shelf
CAM_Z = SHELF_Z + SHELF_T  # camera bottom
CEIL = CAM_Z + CAM_H + TOP_GAP
IPAD_X0 = -IW / 2 + POCKET  # stopper face; iPad runs from here to the +X wall
XC = IPAD_X0 + IPAD_W / 2  # screen, lens and tripod centre
X_CAM = XC - LENS_X_OFF  # camera body centre
TRIPOD_Y0 = D_IN - TRIPOD_D
CAM_Y0 = TRIPOD_Y0 + TRIPOD_D / 2 - SOCKET_Y  # camera front face, socket over the opening centre
AXIS_Y = CAM_Y0 + SOCKET_Y  # tripod screw / column axis (x = XC)
LENS_ZA = CAM_Z + LENS_Z
SCREEN_ZC = BAY + IPAD_BODY_H / 2  # the iPad rests on the ledge; the button gap is above it
RING_OD = LENS_D + 2 * LENS_GAP + 28  # white lens ring; OD kept from the first print
# The ring is glued onto the flat front face (no recess: printed front face down, a recess's ledge strings).
# A thin collar on its back drops into the lens hole to centre it.
RING_PROUD = 2.0  # the ring stands this far out of the front face
RING_FIT = 0.15  # radial clearance of the collar in the lens hole, for the glue
COLLAR_T, COLLAR_L = 0.8, 1.5  # collar wall (2 lines) and how far it goes into the hole
PORT_Z = BAY + IPAD_BODY_H / 2
# horizontal print seam at about half height (6 even pieces), on the plug cut's top edge so no sliver is left
SEAM_Z = PORT_Z + 40
# 'LOOK HERE' sign: its own print, pinned onto the roof (25 mm letters make it too wide to share a shell piece)
CREST_W, CREST_H, SIGN_D = 230.0, 48.0, 10.0
SIGN_Y0 = -T + 3  # sign front, just behind the roof's 3 mm front fillet
TEXT_H = 25.0  # letter height, L to E
TEXT_SIZE = 33.8  # font size giving TEXT_H in bold sans (asserted in look_here)
# vertical print seams: left of the lens ring and tripod opening; right of the ring, short of the shelf's cable hole
SEAMS_X = (XC - 80, XC + 64)
# camera power cord (dummy battery, out of the battery door on the grip side): it drops through the shelf
# about at the left seam, ~37 mm in from the shelf's back edge (23.45 shelf edge to camera back + ~14 to the
# cord, from photos of the printed case). Slot open to the back, so the cord slides in with the camera;
# CORD_DEPTH and CORD_WEB set by hand on the model.
CORD_WEB = 45.0  # shelf left between the plate slot and the cord slot
CORD_X0, CORD_X1 = SEAMS_X[0] - 12, XC - PLATE_SLOT / 2 - CORD_WEB
CORD_DEPTH = 62.0  # slot length in from the shelf's back edge
CORD_Y0 = D_IN - CORD_DEPTH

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


@functools.cache  # read-only: callers subtract from it, never relabel it
def shell_body():
    ow = IW + 2 * T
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
    cord = box(CORD_X0, CORD_X1, CORD_Y0, D_IN + 1, SHELF_Z - 1, CAM_Z + 1)  # camera power cord slot
    body -= bd.fillet(cord.edges().filter_by(bd.Axis.Z).group_by(bd.Axis.Y)[0], 3)

    # screen window with a stepped bezel
    body -= bd.extrude(on_front(bd.Pos(XC, SCREEN_ZC) * bd.RectangleRounded(SCREEN_W, SCREEN_H, 6), 1), T + 2)
    body -= bd.extrude(on_front(bd.Pos(XC, SCREEN_ZC) * bd.RectangleRounded(SCREEN_W + 6, SCREEN_H + 6, 8), -T + 1.2), 2)

    # lens hole, straight through (the white ring glues on round it, its collar in the hole)
    body -= cyl_y(XC, LENS_ZA, LENS_HOLE / 2, -T - 1, 5)

    # (no panel-line groove round the front face: it strung badly printing front face down)

    # cold-shoe foot under the ceiling
    foot_top = CAM_Z + CAM_H - SHOE_TOP_BELOW
    fy = foot_y0()
    foot = box(XC - 9.2, XC + 9.2, fy, fy + FOOT_LEN, foot_top - 1.8, foot_top)
    foot = bd.chamfer(foot.edges().filter_by(bd.Axis.X).group_by(bd.Axis.Y)[-1], 0.6)
    body += foot + box(XC - 5, XC + 5, fy + 1, fy + FOOT_LEN - 1, foot_top - 0.2, CEIL + 0.5)

    return body


def foot_y0():
    """Front end of the cold-shoe foot; its back end stays where the first print had it."""
    return CAM_Y0 + SHOE_Y0 + SHOE_BACK + SHOE_LEN - FOOT_LEN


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


PIN_HOLE_D = 3.0  # loose: the pins only align the pieces, glue holds them
PIN_SKIN = 0.5  # least wall left around a pin hole (asserted in booth_shell)
PIN_HOLE_L = 16.0  # each hole runs half this into the parts on either side of the seam


def pin_sites():
    """(axis, centre, group) of every pin across the print seams; 8 mm each side of the seam.

    Only where the wall leaves PIN_SKIN round the hole: not in the 3 mm support wall or ledge.
    """
    ow = IW + 2 * T
    sites = []
    for sx in SEAMS_X:  # vertical seams: floor, ceiling, shelf; front wall above lens, below and above window
        for y in (10, D_IN / 2, D_IN - 10):
            sites += [("x", (sx, y, -T / 2)), ("x", (sx, y, CEIL + T / 2))]
            if not (sx == SEAMS_X[0] and y > CORD_Y0):  # no shelf pin in the cord slot
                sites += [("x", (sx, y, SHELF_Z + SHELF_T / 2))]
        sites += [("x", (sx, -T / 2, CEIL - 4)), ("x", (sx, -T / 2, BAY / 2)), ("x", (sx, -T / 2, SHELF_Z - 5))]
    # horizontal seam: front wall left of the window (the right strip is too narrow, the middle is window)
    for x in (-141, -128):
        sites += [("z", (x, -T / 2, SEAM_Z))]
    for y in (20, D_IN / 2, D_IN - 15):  # side walls
        sites += [("z", (-ow / 2 + T / 2, y, SEAM_Z)), ("z", (ow / 2 - T / 2, y, SEAM_Z))]
    group = lambda ax, c: "level" if ax == "z" else ("top" if c[2] > SEAM_Z else "bottom")
    sign = [("z", (XC + dx, SIGN_Y0 + SIGN_D / 2, CEIL + T), "sign") for dx in (-95, 0, 95)]  # sign onto roof
    # column brace flanges onto the floor, 2 per half; through flange + floor (z -4..11)
    brace = [("z", (XC + sx * (TRIPOD_W / 2 + 5), y, (BRACE_H - T) / 2), "brace") for sx in (-1, 1) for y in (25, 85)]
    return [(ax, c, group(ax, c)) for ax, c in sites] + sign + brace


def along(axis, centre, solid):
    """Place a Z-axis solid centred at `centre`, turned onto `axis`."""
    return bd.Pos(*centre) * (bd.Rot(0, 90, 0) if axis == "x" else bd.Rot(0, 0, 0)) * solid


def pin_holes():
    """Loose PIN_HOLE_D holes, PIN_HOLE_L long, for the printed octagonal pins."""
    return [along(ax, c, bd.Cylinder(PIN_HOLE_D / 2, PIN_HOLE_L)) for ax, c, _ in pin_sites()]


def check_pin_skin(body):
    """Every seam pin hole has at least PIN_SKIN of wall round it, inside the shell."""
    for ax, c, g in pin_sites():
        if g in ("top", "bottom", "level"):
            probe = along(ax, c, bd.Cylinder(PIN_HOLE_D / 2 + PIN_SKIN, PIN_HOLE_L))
            short = (probe - body).volume
            assert short < 1e-3, f"pin at {tuple(round(v, 1) for v in c)} breaks out of the wall ({short:.2f} mm3)"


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


@functools.cache
def _drilled():
    return shell_body() - pin_holes()


def shell():
    """The shell with pin holes; built once per run, each caller gets its own copy to label."""
    s = copy.copy(_drilled())
    s.label = "shell"
    s.color = WOOD
    return s


def lens_ring():
    """White ring glued onto the flat front face round the lens hole, RING_PROUD thick; a collar on its back
    drops COLLAR_L into the hole to centre it. Prints front face down, collar up: no support."""
    collar_od = LENS_HOLE - 2 * RING_FIT
    ring_id = collar_od - 2 * COLLAR_T  # white face runs over the hole's edge, down to the collar's bore
    r = cyl_y(XC, LENS_ZA, RING_OD / 2, -T - RING_PROUD, -T) + cyl_y(XC, LENS_ZA, collar_od / 2, -T - 0.5, -T + COLLAR_L)
    r -= cyl_y(XC, LENS_ZA, ring_id / 2, -T - RING_PROUD - 1, 0)
    r = bd.fillet(r.edges().filter_by(bd.GeomType.CIRCLE).group_by(bd.Axis.Y)[0], 0.6)  # soften the front edges
    r.label = "lens_ring"
    r.color = WHITE
    return r


def camera_ghost():
    cam = box(X_CAM - (CAM_W - ALLOW) / 2, X_CAM + (CAM_W - ALLOW) / 2, CAM_Y0, CAM_Y0 + CAM_D - ALLOW, CAM_Z, CAM_Z + CAM_H)
    return cam + cyl_y(XC, LENS_ZA, LENS_D / 2, CAM_Y0 - LENS_LEN, CAM_Y0)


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


PIN_D, PIN_L = 2.4, 15.0  # printed octagonal pin, PIN_D across flats, for the PIN_HOLE_D holes
PIN_CORNER = PIN_D / math.cos(math.pi / 8)  # across corners, 2.6: 0.2 mm clear of the hole at the corners
PIN_CHAMFER = 0.4  # lead-in at each end
PIN_SPARES = 6


def pin_count():
    return len(pin_sites()) + PIN_SPARES


def pin_shape():
    """One octagonal pin along Z, centred, flats facing +-X and +-Y, chamfered ends."""
    sec = bd.RegularPolygon(PIN_D / 2, 8, major_radius=False, rotation=22.5)
    p = bd.extrude(sec, PIN_L / 2, both=True)
    return bd.chamfer(p.edges().group_by(bd.Axis.Z)[0] + p.edges().group_by(bd.Axis.Z)[-1], PIN_CHAMFER)


def pin_part():
    """One printed pin along +X from x=0, lying on a flat (z=-PIN_D/2)."""
    return bd.Pos(PIN_L / 2, 0, 0) * bd.Rot(0, 90, 0) * pin_shape()


def pins():
    """Alignment pins lying flat on the plate: one per hole pair, plus spares."""
    pin = pin_part()
    cols = 6
    out = [bd.Pos((k % cols) * (PIN_L + 4), (k // cols) * 5, PIN_D / 2) * pin for k in range(pin_count())]
    c = bd.Compound(out)
    c.label = "pins"
    c.color = WOOD
    return c


_XS = (-500, *SEAMS_X, 500)
_ZS = {"bottom": (-500, SEAM_Z), "top": (SEAM_Z, 500)}
PIECES = {  # name -> (x0, x1, z0, z1): 3 across, above and below SEAM_Z
    f"{row}_{col}": (_XS[i], _XS[i + 1], *_ZS[row])
    for row in ("bottom", "top")
    for i, col in enumerate(("left", "middle", "right"))
}


def _solids(x0, x1, z0, z1):
    return list((shell() & box(x0, x1, -100, 200, z0, z1)).solids())


def shell_piece(name):
    """One shell piece as built; it prints front face down, so its width and height lie on the bed."""
    p = _solids(*PIECES[name])
    p = p[0].fuse(*p[1:]).clean() if len(p) > 1 else p[0]
    assert len(p.solids()) == 1, f"{name} is {len(p.solids())} loose solids"
    bb = p.bounding_box().size
    on_bed = sorted((bb.X, bb.Z))
    assert on_bed[0] <= BED[0] and on_bed[1] <= BED[1] and bb.Y <= BED[2], f"{name} {bb} does not fit the X2D front face down {BED}"
    p.label = f"shell_{name}"
    p.color = WOOD
    return p


@model
def booth_shell():
    check_pin_skin(shell_body())
    return shell()


@model
def booth_assembly():
    s, ring = shell(), lens_ring()
    for d in (LENS_D, LENS2_D):
        lens = cyl_y(XC, LENS_ZA, d / 2, CAM_Y0 - LENS_LEN, CAM_Y0)  # the barrel alone (the body sits on the shelf)
        for part in (s, ring):
            clear = part.distance_to(lens)
            assert clear >= 1.0, f"{d} mm lens only {clear:.2f} mm from {part.label}"
    a = bd.Compound(children=[s, crest(), look_here(), ring, column_brace(), *ghosts()])
    a.label = "booth"
    return a


# part -> translation keys (time s, offset from as built); the guide reads as the glue steps
TOP_UP = (0, 0, 260)
GUIDE = {
    "shell_bottom_left": [(0, (0, 0, 0))],
    "pins_bottom": [(0, (0, 0, -120)), (0.5, (0, 0, -120)), (1.5, (0, 0, 0))],
    "shell_bottom_middle": [(0, (120, 0, 0)), (1.5, (120, 0, 0)), (2.5, (0, 0, 0))],
    "shell_bottom_right": [(0, (220, 0, 0)), (2.5, (220, 0, 0)), (3.5, (0, 0, 0))],
    "shell_top_left": [(0, TOP_UP), (7.5, TOP_UP), (8.5, (0, 0, 0))],
    "pins_top": [(0, (0, 0, 380)), (3.5, (0, 0, 380)), (4.5, TOP_UP), (7.5, TOP_UP), (8.5, (0, 0, 0))],
    "shell_top_middle": [(0, (120, 0, 260)), (4.5, (120, 0, 260)), (5.5, TOP_UP), (7.5, TOP_UP), (8.5, (0, 0, 0))],
    "lens_ring": [(0, (0, -150, 0)), (8.5, (0, -150, 0)), (9.3, (0, 0, 0))],  # glued onto the front, collar in the lens hole
    "shell_top_right": [(0, (220, 0, 260)), (5.5, (220, 0, 260)), (6.5, TOP_UP), (7.5, TOP_UP), (8.5, (0, 0, 0))],
    "pins_level": [(0, (0, 0, 120)), (6.5, (0, 0, 120)), (7.5, (0, 0, 0))],
    "pins_sign": [(0, (0, 0, 380)), (8.5, (0, 0, 380)), (9.3, (0, 0, 0))],
    "sign": [(0, (0, 0, 450)), (9.3, (0, 0, 450)), (10.3, (0, 0, 0))],
    "look_here": [(0, (0, 0, 450)), (9.3, (0, 0, 450)), (10.3, (0, 0, 0))],
    "column_brace": [(0, (0, 150, 0)), (11.7, (0, 150, 0)), (12.5, (0, 0, 0))],
    "pins_brace": [(0, (0, 0, 60)), (12.5, (0, 0, 60)), (13.1, (0, 0, 0))],
    "tripod": [(0, (0, 0, -350)), (13.5, (0, 0, -350)), (14.5, (0, 250, 0)), (16.5, (0, 0, 0))],
    "xt3": [(0, (0, 250, 0)), (14.5, (0, 250, 0)), (16.5, (0, 0, 0))],  # camera + tripod slide in together
    "ipad": [(0, (400, 0, 0)), (17.0, (400, 0, 0)), (18.5, (0, 0, 0))],
}


@model
def booth_assembly_guide():
    """Assembly guide with alignment pins; the animation plays in the exported GLB.

    1 pins into the bottom's vertical seams, 2 bottom-middle on, 3 bottom-right on, 4 pins into the
    top's vertical seams, 5-6 top-middle and top-right on, 7 pins into the bottom's top edge, 8 top
    lowers on, 9 pins into the roof, 10 sign on, 11 white lens ring glued on, collar in the lens hole (with 9), 12 column brace glued + pinned into the
    floor, 13 camera and tripod slide in together from the back (column into the brace slot), 14 iPad.
    """
    parts = {f"shell_{q}": shell_piece(q) for q in PIECES}
    pin = pin_shape()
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
    assert set(GUIDE) == set(parts), f"GUIDE and guide parts differ: {set(GUIDE) ^ set(parts)}"
    anim = animation(a, "assemble", duration=19.5)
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
def print_shell_bottom_middle():
    return shell_piece("bottom_middle")


@model
def print_shell_bottom_right():
    return shell_piece("bottom_right")


@model
def print_shell_top_left():
    return shell_piece("top_left")


@model
def print_shell_top_middle():
    return shell_piece("top_middle")


@model
def print_shell_top_right():
    return shell_piece("top_right")


@model
def print_lens_ring():
    """White lens ring, printed on its own and glued onto the front round the lens hole."""
    return lens_ring()


if __name__ == "__main__":
    booth_shell()
    booth_assembly()
    print_shell_bottom_left()
    print_shell_bottom_middle()
    print_shell_bottom_right()
    print_shell_top_left()
    print_shell_top_middle()
    print_shell_top_right()
    booth_assembly_guide()
    print_pins()
    print_sign()
    print_column_brace()
    print_look_here()
    print_lens_ring()
