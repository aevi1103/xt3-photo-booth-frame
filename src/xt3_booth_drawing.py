"""Engineering drawing of the XT3 photobooth case: assembled shell, lens ring, alignment pin.

Run: cad run src/xt3_booth_drawing.py  ->  PDF/xt3_booth_drawing.pdf
"""

import build123d as bd
from cad.eng_drawing import Sheet, eng_drawing
from xt3_booth_case import (
    BAY, BRACE_H, CEIL, D_IN, IPAD_H, IPAD_T, IW, LENS_HOLE, LENS_ZA, PIN_D, PORT_Z, SCREEN_H, SCREEN_W,
    SCREEN_ZC, T, TEXT_RAISE, TEXT_SIZE, TRIPOD_D, TRIPOD_W, TRIPOD_Y0, XC, lens_ring, RING_PROUD, RING_FIT, RING_OD, COLLAR_T, COLLAR_L, booth_shell, crest,
    AXIS_Y, BRACE_FIT, COLUMN_D, SIGN_D, SIGN_Y0, column_brace, look_here, look_here_text, pin_part, pin_sites,
    PIECES, PIN_HOLE_D, PIN_HOLE_L, PIN_L, SEAMS_X, SEAM_Z, pin_count, FOOT_LEN, foot_y0,
)

N_SEAM = sum(g in ("top", "bottom", "level") for *_, g in pin_sites())
N_SIGN = sum(g == "sign" for *_, g in pin_sites())
N_BRACE = sum(g == "brace" for *_, g in pin_sites())
SIGN_PIN_OUT = PIN_L - PIN_HOLE_L / 2  # a pin seated in the sign's hole shows this much

NOTES = [
    "ALL DIMENSIONS NOMINAL, MM. FIT CLEARANCES ARE BUILT IN: 2 MM ON CAMERA, IPAD AND LENS.",
    f"MATERIAL PLA. BAMBU LAB X2D, {len(PIECES)} SHELL PIECES, EACH PRINTED FRONT FACE DOWN (TREE SUPPORT IN THE IPAD SLOT).",
    f"SEAMS: {SEAM_Z + T:.2f} UP (HALF HEIGHT), AND {XC - SEAMS_X[0]:.0f} MM LEFT / {SEAMS_X[1] - XC:.0f} MM RIGHT OF THE LENS AXIS.",
    f"GLUE SEAMS WITH GEL CA. {N_SEAM} LOOSE Ø{PIN_HOLE_D} MM PIN HOLES ONLY ALIGN THE PIECES (PINS: SHEET 2).",
    f"LOOK HERE SIGN (SHEET 3) PRINTS SEPARATELY; {N_SIGN} PINS INTO THE ROOF HOLES.",
    "COLUMN BRACE (SHEET 4) HUGS THE TRIPOD CENTRE COLUMN IN THE FLOOR OPENING.",
    f"BACK OPEN. CAMERA HANGS FROM INTEGRAL COLD-SHOE FOOT UNDER THE CEILING ('SHOE': FRONT FACE TO FOOT, {FOOT_LEN:.0f} LONG).",
    "IPAD SLIDES IN FROM THE RIGHT, USB-C END FIRST, AGAINST END STOPS.",
]


@eng_drawing(out="../PDF/xt3_booth_drawing.pdf")
def xt3_booth_drawing():
    shell = booth_shell().shape
    s1 = Sheet("A3", scale=0.25, title="XT3 PHOTOBOOTH CASE", part_number="XT3-BOOTH-001",
               material="PLA", revision="F", notes=NOTES)
    front = s1.view(shell, "front", at=(95, 185))
    right = s1.view(shell, "right", at=(240, 185))
    bottom = s1.view(shell, "bottom", at=(335, 105))
    s1.view(shell, "iso", at=(345, 215), scale=0.15, label="ISO (1:6.7)")

    front.overall()
    front.hole((XC, -T, LENS_ZA), LENS_HOLE, thru=True, label="LENS", angle=20)
    x_l = -IW / 2 - T  # case left edge
    for sx in SEAMS_X:  # vertical print seams, from the left edge
        front.dim((x_l, -T, -T), (sx, -T, -T), offset=-12 if sx == SEAMS_X[0] else -24, text=f"{sx - x_l:.1f} SEAM")
    front.dim((x_l, -T, -T), (x_l, -T, SEAM_Z), offset=-24, text=f"{SEAM_Z + T:.2f} SEAM")
    x_rt = IW / 2 + T  # case right edge
    front.dim((x_rt, -T, -T), (XC, -T, LENS_ZA), orientation="v", text=f"{LENS_ZA + T:.2f} LENS CL")  # lens centre height
    front.dim((XC - SCREEN_W / 2, -T, SCREEN_ZC), (XC + SCREEN_W / 2, -T, SCREEN_ZC))
    front.dim((XC, -T, SCREEN_ZC - SCREEN_H / 2), (XC, -T, SCREEN_ZC + SCREEN_H / 2))

    right.overall()
    x_r = IW / 2 + T
    right.dim((x_r, 0, PORT_Z), (x_r, IPAD_T, PORT_Z), orientation="h")
    right.dim((x_r, IPAD_T / 2, BAY), (x_r, IPAD_T / 2, BAY + IPAD_H))
    fy = foot_y0()  # cold-shoe foot front, from the front face
    right.dim((x_r, -T, -T), (x_r, fy, -T), orientation="h", offset=-12, text=f"{fy + T:.2f} SHOE")
    right.dim((x_r, fy, -T), (x_r, fy + FOOT_LEN, -T), orientation="h", offset=-24)

    bottom.dim((XC - TRIPOD_W / 2, D_IN - 20, -T), (XC + TRIPOD_W / 2, D_IN - 20, -T))
    bottom.dim((XC + TRIPOD_W / 2, TRIPOD_Y0, -T), (XC + TRIPOD_W / 2, D_IN, -T))
    bottom.note("TRIPOD OPENING, OPEN TO BACK", (XC - TRIPOD_W / 2, TRIPOD_Y0 + TRIPOD_D / 2, -T), offset=(-50, 6))

    ring = lens_ring()
    s2 = Sheet("A3", scale=1.0, title="LENS RING + ALIGNMENT PIN", part_number="XT3-BOOTH-002",
               material="PLA WHITE (RING)", revision="H",
               notes=[f"LENS RING: WHITE, PRINTED SEPARATELY (FRONT FACE DOWN), Ø{RING_OD:.2f} X {RING_PROUD:.1f}, GLUED ONTO THE FLAT FRONT FACE.",
                      f"BACK COLLAR {COLLAR_T} WALL X {COLLAR_L} LONG CENTRES IT IN THE Ø{LENS_HOLE:.2f} LENS HOLE, {RING_FIT} MM RADIAL CLEARANCE.",
                      f"PIN: OCTAGON {PIN_D} A/F X {PIN_L:.0f}, 0.4 CHAMFERS, PRINT {pin_count()} LYING ON A FLAT ({len(pin_sites())} USED).",
                      f"ALL PIN HOLES Ø{PIN_HOLE_D}: 0.3 MM CLEAR ON THE FLATS, 0.2 ON THE CORNERS. PINS ONLY ALIGN, GLUE HOLDS."])
    r_front = s2.view(ring, "front", at=(95, 200))
    r_top = s2.view(ring, "top", at=(95, 105))
    r_front.overall()
    r_front.hole((XC, -T, LENS_ZA), LENS_HOLE - 2 * (RING_FIT + COLLAR_T), thru=True)
    r_top.overall()

    pin = pin_part()
    p_side = s2.view(pin, "front", at=(250, 200), scale=5.0, label="PIN (5:1)")
    p_end = s2.view(pin, "right", at=(250, 130), scale=5.0, label="PIN END (5:1)")
    p_side.overall()
    p_end.dim((PIN_L, -PIN_D / 2, -PIN_D / 2), (PIN_L, -PIN_D / 2, PIN_D / 2), orientation="v", text=f"{PIN_D} A/F")

    # sheet 3: the LOOK HERE sign and its lettering
    sign = bd.Compound(children=[crest(), look_here()])
    words = look_here_text().bounding_box()
    s3 = Sheet("A3", scale=1.0, title="LOOK HERE SIGN", part_number="XT3-BOOTH-003",
               material="PLA (SIGN BROWN, LETTERS WHITE)", revision="C",
               notes=[f"LETTERING: 'LOOK HERE', BOLD SANS, {TEXT_SIZE:.0f} MM FONT SIZE, RAISED {TEXT_RAISE} MM, WHITE.",
                      "SIGN PRINTS ON ITS OWN PLATE, BACK DOWN; LETTERS IN FILAMENT 2 (X2D DUAL NOZZLE).",
                      f"INSTALL: GLUE {N_SIGN} PINS FULLY INTO THE SIGN'S BOTTOM HOLES (CA), {SIGN_PIN_OUT:.1f} MM SHOWING.",
                      f"CA ON THE ROOF, THEN LOWER THE SIGN'S PINS INTO THE {N_SIGN} ROOF HOLES",
                      f"(THROUGH HOLES: PIN ENDS STAND {SIGN_PIN_OUT - T:.1f} MM BELOW THE CEILING)."])
    s_front = s3.view(sign, "front", at=(160, 200), label="SIGN FRONT (1:1)")
    s_side = s3.view(sign, "right", at=(350, 200), scale=2.0, label="SIGN SIDE (2:1)")
    s_front.overall()
    y = words.min.Y
    z_mid = (words.min.Z + words.max.Z) / 2
    s_front.dim((words.min.X, y, z_mid), (words.max.X, y, z_mid), offset=-30)  # word width
    s_front.dim((words.max.X, y, words.min.Z), (words.max.X, y, words.max.Z), offset=30)  # letter height
    x_s = XC
    s_side.dim((x_s, words.max.Y, words.max.Z), (x_s, words.min.Y, words.max.Z), orientation="h")  # raise
    s_side.dim((x_s, SIGN_Y0, words.min.Z - 5), (x_s, SIGN_Y0 + SIGN_D, words.min.Z - 5), orientation="h", offset=-60)  # thickness
    s_bot = s3.view(sign, "bottom", at=(160, 125), label="SIGN BOTTOM (1:1)")
    holes = [c for _, c, g in pin_sites() if g == "sign"]
    s_bot.hole(holes[2], PIN_HOLE_D, depth=8, count=3, label="PIN")
    s_bot.dim((holes[0][0], holes[0][1], holes[0][2]), (holes[2][0], holes[2][1], holes[2][2]))

    # sheet 4: column brace (both halves, as installed)
    brace = column_brace()
    s4 = Sheet("A3", scale=1.0, title="COLUMN BRACE", part_number="XT3-BOOTH-004",
               material="PLA", revision="B",
               notes=[f"SLOT FITS THE {COLUMN_D} MM TRIPOD CENTRE COLUMN WITH {BRACE_FIT} MM CLEARANCE.",
                      "PRINT FLANGE-TOP DOWN, NO SUPPORT.",
                      f"GLUE INTO THE FLOOR OPENING WITH CA, SLOT TO THE BACK, AND PIN WITH {N_BRACE} PINS.",
                      "CAMERA AND TRIPOD SLIDE IN TOGETHER FROM THE BACK; COLUMN ENTERS THE SLOT.",
                      "RAISE THE CENTRE COLUMN SO THE LEG HUB CLEARS THE CASE FLOOR."])
    b_top = s4.view(brace, "top", at=(120, 205), label="TOP (1:1)")
    b_front = s4.view(brace, "front", at=(120, 120), label="FRONT (1:1)")
    b_iso = s4.view(brace, "iso", at=(300, 190), scale=1.5, label="ISO (1.5:1)")
    b_top.overall()
    r = COLUMN_D / 2 + BRACE_FIT
    b_top.dim((XC - r, AXIS_Y + 15, BRACE_H), (XC + r, AXIS_Y + 15, BRACE_H))  # slot width
    b_top.note("OPEN TO BACK, 5 MM LEAD-IN EACH SIDE", (XC + r + 2.5, D_IN, BRACE_H), offset=(40, -10))
    b_front.overall()
    return [s1, s2, s3, s4]


if __name__ == "__main__":
    xt3_booth_drawing()
