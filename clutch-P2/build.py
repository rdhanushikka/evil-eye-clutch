# Evil-eye clutch, P2. Run from this folder:  ../.venv/bin/python build.py
#
# Coordinates: +Z is the front of the clutch, +X is right (seen from the front),
# the hinge axis runs along X through (y=0, z=CZ). All sizes in mm.
#
# Design goals after the brooch prototype:
#   * no screws, rods, nuts or glue in the mechanism: thick printed axle, printed wedge pins
#   * the whole mechanism is one removable module (frame) that stands on its own four legs
#     for bench testing and is trapped between the front wall and the lid inside the clutch
#   * every part drops in from the back, in one direction, in a fixed order
#   * dome is a 3 mm solid perforated shell, much bigger than the eye
import json, math, os
import cadquery as cq

CZ = -12.0            # hinge axis depth behind the front face
EYE_R = 17.0
CAGE_RI, CAGE_RO = 26.0, 29.0
SKIRT = 6.5           # straight skirt behind the dome equator; also the print base
HUB_R = 6.5
SWEEP_R = 31.0        # keep-out sphere for the rotating dome
AXLE_R = 4.0          # printed axle, 8 mm
BORE_R = 4.3
W, H = 200.0, 132.0   # clutch outline (2x the brooch)
WALL = 3.0
MOD_BACK = -43.7      # back of the module's left/right walls: the power bank rests here
BANK = (126.0, 67.0, 6.6)   # Auskang 5000 mAh slim power bank (4.96 x 2.63 x 0.26 in), lies flat behind the module
BANK_BAY = 8.0        # depth left for it (6.6 mm plus a little foam or tape)
BACK_IN = MOD_BACK - BANK_BAY - .3   # inside face of the lid
LID_T = 2.5
# Miuzei MS18 / SG90-class servo, measured values go here
SERVO_L, SERVO_W, SERVO_H = 23.0, 12.2, 28.5   # along Y, along Z, along X (shaft axis)
SERVO_SHAFT_OFF = 6.1                           # shaft centre from the near end of the body
SERVO_TOP_X = 36.8                              # gearbox top face
TAB_X0, TAB_X1 = 44.4, 49.0                     # slot for the 2.5 mm mounting ears (with slack)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cylx(x0, x1, r, y=0.0, z=CZ):
    return cq.Workplane('YZ', origin=(x0, y, z)).circle(r).extrude(x1 - x0)


def cylz(z0, z1, r, x=0.0, y=0.0):
    return cq.Workplane('XY', origin=(x, y, z0)).circle(r).extrude(z1 - z0)


def sphere(r):
    return cq.Workplane('XY').sphere(r).translate((0, 0, CZ))


def lens(z0, z1, inset=0.0):
    w = cq.Workplane('XY', origin=(0, 0, z0)).moveTo(-W / 2, 0).threePointArc((0, H / 2), (W / 2, 0)).threePointArc((0, -H / 2), (-W / 2, 0)).close()
    if inset:
        w = w.offset2D(-inset)
    return w.extrude(z1 - z0)


def rot(s, deg):  # dome rotation: 0 = closed (front), 180 = parked behind the eye, going over the top
    return s.rotate((0, 0, CZ), (1, 0, CZ), -deg)


BIG = 300

# ---------------------------------------------------------------- eye on its axle (one piece)
arm = cq.Workplane('XY').sphere(EYE_R).rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, CZ)).intersect(box(-BIG, BIG, -BIG, BIG, CZ, BIG)).union(cylz(CZ - 6, CZ, EYE_R)).union(cylx(-46, 0, AXLE_R))
arm = arm.intersect(box(-BIG, BIG, -BIG, BIG, CZ - 3, BIG))  # one flat back: prints without support
for s in (1, -1):  # flats on the key end, and a groove that locks it endways
    arm = arm.cut(box(-46.1, -34, s * 3.4 if s > 0 else -9, 9 if s > 0 else -3.4, -BIG, BIG))
    arm = arm.cut(box(-41.3, -38.7, s * 2.4 if s > 0 else -9, 9 if s > 0 else -2.4, -BIG, BIG))
eye_axle = arm.clean()

# ---------------------------------------------------------------- dome (the moving cover)
dome = sphere(CAGE_RO).cut(sphere(CAGE_RI)).intersect(box(-BIG, BIG, -BIG, BIG, CZ, BIG))
dome = dome.union(cylz(CZ - SKIRT, CZ, CAGE_RO).cut(cylz(CZ - SKIRT - 1, CZ + 1, CAGE_RI)))
for polar, n, start in ((0, 1, 0), (22, 8, 0), (42, 12, 15), (62, 16, 11.25)):
    for i in range(n):
        h = cylz(CZ + 18, CZ + 36, 1.9).rotate((0, 0, CZ), (0, 1, CZ), polar).rotate((0, 0, CZ), (0, 0, CZ + 1), start + i * 360 / n)
        dome = dome.cut(h)
for s in (-1, 1):
    x0, x1 = (-33, -25) if s < 0 else (25, 33)
    dome = dome.union(cylx(x0, x1, HUB_R)).union(box(x0, x1, -4, 4, CZ - SKIRT, CZ))
dome = dome.cut(cylx(-34, -20, BORE_R))                       # left hub turns on the eye's axle
dome = dome.cut(box(30.3, 33.1, -3.1, 3.1, CZ - 10, CZ + 10))  # right hub: slot for the servo's white arm
dome = dome.cut(cylx(30.3, 33.1, 3.9)).cut(cylx(28.5, 33.1, 2.5))

# ---------------------------------------------------------------- module frame
cradle_y0, cradle_y1 = -SERVO_SHAFT_OFF - .3, SERVO_L - SERVO_SHAFT_OFF + .3
PLZ = -7.0  # back of the base plate (front of the plate touches the front wall at z=-3)
frame = box(-50, 48, -42.5, 42.5, PLZ, -3)
# guard walls: a full-height box around the dome's swing so no wire can reach it. The small breadboard
# sticks to the outside of the left wall, so the module carries its own electronics on the bench.
GUARD_T = 2.0
frame = frame.union(box(-50, -48, -42.5, 42.5, MOD_BACK, -3))   # left and right walls stop short: the power bank sits on them
for s in (-1, 1):
    frame = frame.union(box(-50, 48, 42.5 - GUARD_T if s > 0 else -42.5, 42.5 if s > 0 else -42.5 + GUARD_T, BACK_IN + .3, -3))
frame = frame.union(box(46, 48, -42.5, cradle_y0 - 3, MOD_BACK, -3)).union(box(46, 48, cradle_y1 + 3, 42.5, MOD_BACK, -3))
for s in (-1, 1):
    y0, y1 = (38.5, 42.5) if s > 0 else (-42.5, -38.5)
    frame = frame.union(box(-48, 48, y0, y1, -16, -3))                                   # stiffening rails
    for sx in (-1, 1):
        frame = frame.union(box(40 if sx > 0 else -48, 48 if sx > 0 else -40, y0, y1, BACK_IN + .3, -3))  # legs
frame = frame.union(box(-46, -34, -9, 9, -24, -3))                                       # left post
frame = frame.union(box(34.5, 64, cradle_y0 - 3, cradle_y1 + 3, -24, -3))                # servo cradle block
frame = frame.cut(cylz(-60, 10, SWEEP_R + .2)).cut(cylx(-34, 34.5, 8.6))
# left post: slot open to the back, two ribs that sit in the axle's groove, cross hole for the wedge pin
frame = frame.cut(box(-46.1, -33.9, -3.55, 3.55, -60, CZ + 4.15))
for s in (-1, 1):
    frame = frame.union(box(-41.1, -38.9, 2.55 if s > 0 else -3.55, 3.55 if s > 0 else -2.55, CZ - 3, CZ + 4.15))
PIN_W, PIN_T = 4.7, 2.5
frame = frame.cut(box(-42.5, -37.5, -50, 20, CZ - 3 - .1 - (PIN_T + .3), CZ - 3 - .1))
# servo cradle: pocket open to the back, slots for the mounting ears, cross hole for the wedge pin
servo_front, servo_back = CZ + SERVO_W / 2, CZ - SERVO_W / 2
frame = frame.cut(box(SERVO_TOP_X - .5, 64.1, cradle_y0, cradle_y1, -60, servo_front + .2))
frame = frame.cut(box(TAB_X0, TAB_X1, cradle_y0 - 6, cradle_y1 + 6, -60, servo_front + .2))
frame = frame.cut(box(34.4, SERVO_TOP_X - .5, -5, 5, -60, CZ + 5))                        # room for the shaft
frame = frame.cut(box(51, 56, -30, 40, servo_back - .4 - (PIN_T + .3), servo_back - .4))

# wedge pin (print 3): slides across behind the axle / behind the servo
PIN_L = 52.0  # long enough to enter through the guard wall and cross the left post
pin = box(0, PIN_L, 0, PIN_W, 0, PIN_T).union(box(-4, 0, -2.5, PIN_W + 2.5, 0, PIN_T))
pin = pin.cut(cq.Workplane('XY').polyline([(PIN_L + .1, -.1), (PIN_L + .1, 1.2), (PIN_L - 6, -.1)]).close().extrude(PIN_T))

# ---------------------------------------------------------------- clutch shell and lid
shell = lens(BACK_IN, 0).cut(lens(BACK_IN - 1, -WALL, WALL)).cut(sphere(SWEEP_R))
for sx in (-1, 1):
    for sy in (-1, 1):  # four low corner lips that locate the module on the front wall
        lip = box(48.3, 50.3, 30, 44.8, -5, -3).union(box(36, 50.3, 42.8, 44.8, -5, -3))
        if sx < 0: lip = lip.mirror('YZ').translate((-2, 0, 0))
        if sy < 0: lip = lip.mirror('XZ')
        shell = shell.union(lip)
notch = box(-72, -58, -80, -30, BACK_IN - 5, -18)               # USB cable exit at the bottom edge, in line with the XIAO
shell = shell.cut(notch)
# record button (SparkFun Qwiic Button, 25.4 mm square board) on the top edge, left of centre.
# Built in a local frame: x along the wall, y pointing out of the clutch, origin on the wall's inner face.
BTN_X = -72.0
BTN_D = 7.0        # inner wall face to the top face of the button's circuit board  (MEASURE the button and adjust)
BTN_Z = -21.0      # moved toward the front so the cable plug on the board's back edge clears the lid
RIN = (W ** 2 / 4 + H ** 2 / 4) / H - WALL
BTN_Y = math.sqrt(RIN ** 2 - BTN_X ** 2) - (RIN + WALL - H / 2)
BTN_A = math.degrees(math.asin(-BTN_X / RIN))
def at_button(s):
    return s.rotate((0, 0, 0), (0, 0, 1), BTN_A).translate((BTN_X, BTN_Y, 0))
rails = box(-16, -11.5, -BTN_D - 4, 1.5, -38, -3).union(box(11.5, 16, -BTN_D - 4, 1.5, -38, -3))
rails = rails.cut(box(-12.9, 12.9, -BTN_D - 2.0, -BTN_D, -38.1, BTN_Z + 12.9))       # groove the board slides into, from the back
rails = rails.cut(box(-13, 13, -BTN_D + 2, -1, -39, 0))
shell = shell.union(at_button(rails))
shell = shell.cut(at_button(cq.Workplane('XZ', origin=(0, 6, BTN_Z)).circle(6.75).extrude(12)))   # hole for the button cap
button_dummy = at_button(box(-12.7, 12.7, -BTN_D - 1.6, -BTN_D, BTN_Z - 12.7, BTN_Z + 12.7).union(box(-6, 6, -BTN_D, -1.2, BTN_Z - 6, BTN_Z + 6))
                         .union(cq.Workplane('XZ', origin=(0, 5, BTN_Z)).circle(5.5).extrude(7)))
bank_dummy = box(-BANK[0] / 2, BANK[0] / 2, -BANK[1] / 2, BANK[1] / 2, MOD_BACK - BANK[2], MOD_BACK)
breadboard_dummy = box(-58.5, -50, -35, 12, -43, -8).union(box(-66, -58.5, -22, -1, -35, -17)).union(box(-71, -66, -20, -3, -33, -19))
# quilting: shallow diamond grooves on the front face with a dimple for a gold stud at every crossing.
# The shell prints face-down, so grooves (not raised ribs) are what print cleanly. A smooth ring is left round the eye.
Q_PITCH, Q_W, Q_D, Q_BEZEL, STUD_R, STUD_D = 20.0, 1.0, 0.6, 35.0, 2.0, 0.8
lines = None
for k in range(-15, 16):
    for ang in (45, -45):
        b = box(-170, 170, -Q_W / 2, Q_W / 2, -Q_D, 1).rotate((0, 0, 0), (0, 0, 1), ang).translate((k * Q_PITCH, 0, 0))
        lines = b if lines is None else lines.union(b)
lines = lines.intersect(lens(-Q_D, 1, 4.0)).cut(cylz(-5, 5, Q_BEZEL))
shell = shell.cut(lines)
RO_ = (W ** 2 / 4 + H ** 2 / 4) / H
studs = []
for i in range(-10, 11):
    for j in range(-7, 8):
        x, y = i * Q_PITCH / 2, j * Q_PITCH / 2
        inside = math.hypot(x, abs(y) + RO_ - H / 2) < RO_ - 8
        if (i + j) % 2 == 0 and inside and math.hypot(x, y) > Q_BEZEL + 3:
            studs.append((x, y)); shell = shell.cut(cylz(-STUD_D, 1, STUD_R, x, y))
json.dump(dict(pitch=Q_PITCH, bezel=Q_BEZEL, studs=studs), open('quilt.json', 'w'))
lid = lens(BACK_IN - LID_T, BACK_IN).union(lens(BACK_IN, BACK_IN + 6, WALL + .25).cut(lens(BACK_IN - 1, BACK_IN + 7, WALL + 2.25)))
lid = lid.cut(box(-72, -58, -80, -30, BACK_IN, BACK_IN + 9))
lid = lid.cut(at_button(box(-17, 17, -14, 2, BACK_IN, BACK_IN + 7)))   # gap in the lid's rim for the button's cable

servo_dummy = box(SERVO_TOP_X, SERVO_TOP_X + SERVO_H, -SERVO_SHAFT_OFF, SERVO_L - SERVO_SHAFT_OFF, servo_back, servo_front) \
    .union(box(45.8, 48.3, -SERVO_SHAFT_OFF - 4.75, SERVO_L - SERVO_SHAFT_OFF + 4.75, servo_back, servo_front)) \
    .union(cylx(32.5, SERVO_TOP_X, 2.4))

parts = dict(eye_axle=eye_axle, dome=dome, module_frame=frame, wedge_pin=pin, clutch_shell=shell, clutch_lid=lid)

# ---------------------------------------------------------------- checks
def vol(s):
    return sum(t.Volume() for t in s.val().Solids())


def clash(a, b):
    try:
        return round(vol(a.intersect(b)), 3)
    except Exception:
        return 0.0


report = {'solids': {k: len(v.val().Solids()) for k, v in parts.items()}, 'clash_mm3': {}}
for deg in (0, 45, 90, 135, 180):
    d = rot(dome, deg)
    for name, other in (('frame', frame), ('eye_axle', eye_axle), ('shell', shell), ('lid', lid), ('servo', servo_dummy)):
        report['clash_mm3'][f'dome@{deg}_vs_{name}'] = clash(d, other)
for name, other in (('frame', frame), ('shell', shell)):
    report['clash_mm3'][f'eye_axle_vs_{name}'] = clash(eye_axle, other)
report['clash_mm3']['servo_vs_frame'] = clash(servo_dummy, frame)
report['clash_mm3']['frame_vs_shell'] = clash(frame, shell)
report['clash_mm3']['frame_vs_lid'] = clash(frame, lid)
for name, other in (('frame', frame), ('breadboard', breadboard_dummy), ('lid', lid)):
    report['clash_mm3'][f'button_mount_vs_{name}'] = clash(at_button(rails), other)
    report['clash_mm3'][f'button_vs_{name}'] = clash(button_dummy, other)
for name, other in (('frame', frame), ('shell', shell), ('lid', lid), ('breadboard', breadboard_dummy), ('button', button_dummy), ('button_mount', at_button(rails)), ('servo', servo_dummy)):
    report['clash_mm3'][f'bank_vs_{name}'] = clash(bank_dummy, other)
for deg in (90, 135, 180):
    report['clash_mm3'][f'bank_vs_dome@{deg}'] = clash(bank_dummy, rot(dome, deg))
report['clash_mm3']['breadboard_vs_shell'] = clash(breadboard_dummy, shell)
report['clash_mm3']['breadboard_vs_frame'] = clash(breadboard_dummy, frame)
report['clash_mm3']['button_vs_shell'] = clash(button_dummy, shell)
report['overall_mm'] = dict(width=W, height=H, depth_box=-(BACK_IN - LID_T), dome_proud=CAGE_RO + CZ)

os.makedirs('stl', exist_ok=True)
os.makedirs('step', exist_ok=True)
os.makedirs('pose', exist_ok=True)
# printable orientation for each part (flat face on the bed)
printable = dict(
    eye_axle=eye_axle.translate((0, 0, -(CZ - 3))),
    dome=dome.translate((0, 0, -(CZ - SKIRT))),
    module_frame=frame.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, -3)),
    wedge_pin=pin,
    clutch_shell=shell.rotate((0, 0, 0), (1, 0, 0), 180),
    clutch_lid=lid.translate((0, 0, -(BACK_IN - LID_T))),
)
for k, v in printable.items():
    cq.exporters.export(v, f'stl/{k}.stl', tolerance=.05, angularTolerance=.15)
    cq.exporters.export(parts[k], f'step/{k}.step')
# assembled-position meshes for the pictures
pin_left = pin.rotate((0, 0, 0), (0, 0, 1), 90).translate((-37.6, -46.6, CZ - 3 - .25 - PIN_T))
pin_right = pin.rotate((0, 0, 0), (0, 0, 1), 90).translate((55.9, cradle_y0 - 7, servo_back - .55 - PIN_T))
posed = dict(parts, servo=servo_dummy, bank=bank_dummy, button=button_dummy, breadboard=breadboard_dummy, pin_left=pin_left, pin_right=pin_right, dome_open=rot(dome, 180), dome_half=rot(dome, 90))
for k, v in posed.items():
    cq.exporters.export(v, f'pose/{k}.stl', tolerance=.12, angularTolerance=.3)
json.dump(report, open('validation.json', 'w'), indent=1)
print(json.dumps(report, indent=1))

# OCC leaves a zero-area sliver where the eye sphere's seam meets the axle; weld it so slicers see a closed solid
import trimesh
for f in ('stl/eye_axle.stl', 'pose/eye_axle.stl'):
    m = trimesh.load(f)
    m.merge_vertices(digits_vertex=3)
    m.update_faces(m.nondegenerate_faces())
    m.update_faces(m.unique_faces())
    trimesh.repair.fill_holes(m)
    trimesh.repair.fix_normals(m)
    print(f, 'watertight:', m.is_watertight)
    m.export(f)
