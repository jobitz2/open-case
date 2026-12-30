"""Builds model/build/laptop.glb. Every part is modelled here.
Run: blender -b --factory-startup -P tools/build_laptop.py -- <repo dir>
Units: 1 = 7.5 cm, and a little thicker than a real laptop so the layers can be told apart.
Blender axes: user side = -Y, up = Z. Exported as glTF (Y up, user side = +Z)."""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
COVERS |= {'top_case', 'bottom_cover', 'keyboard', 'keyboard_backlight', 'trackpad', 'lid', 'air_vents'}
rnd = random.Random(7); LIFT = 1.3
def P(pid, system, side='', ex=(0, 0, 0)): return Part(pid, system, side, (ex[0], ex[1], ex[2]+LIFT))   # everything rises, so nothing sinks through the floor
def plate(p, x0, x1, y0, y1, z, t, m, bev=.008): return p.box(((x0+x1)/2, (y0+y1)/2, z), (x1-x0, y1-y0, t), m, bev)

# ================= CASE =================
p = P('top_case', 'case', ex=(0, 0, .75)); T = .335
for a in ((-2.35, 2.35, 1.12, 1.52), (-2.35, -2.0, 0, 1.12), (2.0, 2.35, 0, 1.12), (-2.35, 2.35, -.4, 0), (-2.35, -.72, -1.42, -.4), (.72, 2.35, -1.42, -.4), (-2.35, 2.35, -1.6, -1.42)): plate(p, *a, T, .022, 'alu', .002)
for s in (-1, 1): plate(p, s*2.34-.012, s*2.34+.012, -1.6, 1.52, .195, .27, 'alu', .004)
plate(p, -2.35, 2.35, -1.61, -1.585, .195, .27, 'alu', .004); plate(p, -1.15, 1.15, 1.50, 1.52, .195, .27, 'alu', .004); p.done()
p = P('bottom_cover', 'case', ex=(0, 0, -.62)); B = .045
for a in ((-2.35, 2.35, -1.6, .45), (-2.35, 2.35, 1.25, 1.52), (-1.2, 1.2, .45, 1.25), (-2.35, -2.1, .45, 1.25), (2.1, 2.35, .45, 1.25)): plate(p, *a, B, .022, 'case', .002)
p.done()
p = P('air_vents', 'case', ex=(0, 0, -.85))
for s in (-1, 1):
    for i in range(12): plate(p, s*1.65-.43, s*1.65+.43, .475+i*.066, .505+i*.066, B, .02, 'mesh', 0)
    for i in range(4): plate(p, s*1.65-.44+i*.285, s*1.65-.415+i*.285, .45, 1.25, B, .022, 'mesh', 0)
p.done()
p = P('rubber_feet', 'case', ex=(0, 0, -1.02)); plate(p, -1.9, 1.9, 1.33, 1.43, .018, .036, 'rubber', .012)
for s in (-1, 1): plate(p, s*1.75-.3, s*1.75+.3, -1.45, -1.36, .018, .036, 'rubber', .012)
p.done()
p = P('bottom_screws', 'case', ex=(0, 0, -1.2))
for x in (-2.2, 0, 2.2):
    for y in (-1.5, .1, 1.48): p.cyl((x, y, .034), (x, y, .022), .045, 'steel', 18).cyl((x, y, .034), (x, y, .16), .02, 'steel', 12).box((x, y, .021), (.05, .010, .004), 'black', 0).box((x, y, .021), (.010, .05, .004), 'black', 0)
p.done()

# ================= KEYBOARD AND TRACKPAD =================
p = P('keyboard', 'keys', ex=(0, 0, 1.35)); plate(p, -1.99, 1.99, .01, 1.11, .306, .014, 'dark', .002)
rows = [[1]*14, [1]*13+[1.6], [1.5]+[1]*12+[1.1], [1.75]+[1]*11+[1.85], [2.3]+[1]*10+[2.3], [1, 1, 1, 1.2, 5.6, 1.2, 1, .87, .87, .87]]
for r, ks in enumerate(rows):
    y = 1.02-r*.178; h = .10 if r == 0 else .15; g = .024; u = (3.92-g*(len(ks)-1))/sum(ks); x = -1.96; n = len(ks)
    for k, w in enumerate(ks):
        if not (r == 0 and k == n-1): p.box((x+w*u/2, y, .332), (w*u, h, .034), 'plastic', .010)
        x += w*u+g
p.done()
P('power_button', 'keys', ex=(0, 0, 1.5)).box((1.835, 1.02, .334), (.25, .10, .036), 'steel', .010).lathe((1.835, 1.02, .352), Z, [(.018, 0), (.024, 0), (.024, .003), (.018, .003)], 'white', 20).box((1.835, 1.037, .354), (.007, .026, .003), 'white', 0).done()
P('keyboard_backlight', 'keys', ex=(0, 0, 1.05)).box((0, .56, .290), (3.92, 1.06, .008), 'glow', .002).box((0, .02, .290), (3.6, .03, .014), 'cream', .002).done()
P('trackpad', 'keys', ex=(0, 0, 1.05)).box((0, -.91, .334), (1.42, 1.0, .018), 'steel', .008).box((0, -.91, .318), (1.3, .9, .012), 'pcb', .002).done()
p = P('keyboard_cable', 'keys', ex=(0, 0, .55)); p._faces([[V((-.95, y, z)), V((-.60, y, z)), V((-.60, y, z+.005)), V((-.95, y, z+.005))] for y, z in ((.30, .285), (.22, .27), (.18, .23), (.19, .195), (.24, .185))], 'orange'); p.box((-.775, .26, .188), (.42, .06, .02), 'black', .003).done()
p = P('trackpad_cable', 'keys', ex=(0, 0, .55)); p._faces([[V((.35, y, z)), V((.55, y, z)), V((.55, y, z+.005)), V((.35, y, z+.005))] for y, z in ((-.55, .305), (-.42, .29), (-.33, .24), (-.29, .195), (-.22, .185))], 'orange'); p.box((.45, -.215, .188), (.26, .05, .02), 'black', .003).done()

# ================= MOTHERBOARD =================
Z0 = .165
p = P('motherboard', 'board', ex=(0, 0, 0)); plate(p, -2.08, 2.08, -.27, .32, Z0, .02, 'pcb', .002); plate(p, -1.15, 1.15, .32, 1.25, Z0, .02, 'pcb', .002)
for _ in range(190):
    x, y = rnd.uniform(-1.1, 1.1), rnd.uniform(.3, 1.2)
    if abs(x+.45) < .3 and abs(y-.72) < .26 or abs(x-.45) < .42 and abs(y-.72) < .4: continue
    a, b = rnd.choice(((.018, .034), (.034, .018), (.05, .03))); p.box((x, y, Z0+.014), (a, b, .012), rnd.choice(('steel', 'cream', 'chip', 'chip', 'copper')), 0)
for x, y in ((-2.0, -.2), (2.0, -.2), (-1.08, 1.18), (1.08, 1.18), (0, .28)): p.lathe((x, y, Z0+.009), Z, [(.018, 0), (.04, 0), (.04, .004), (.018, .004)], 'gold', 16)
p.done()
p = P('cpu', 'board', ex=(0, 0, .16)).box((-.45, .72, Z0+.018), (.46, .34, .016), 'green', .003).box((-.49, .72, Z0+.034), (.24, .16, .016), 'mirror', .003).box((-.31, .72, Z0+.032), (.09, .12, .012), 'mirror', .003); p.done()
p = P('gpu_chip', 'board', ex=(0, 0, .16)).box((.45, .72, Z0+.018), (.38, .38, .016), 'green', .003).box((.45, .72, Z0+.034), (.21, .21, .016), 'mirror', .003); p.done()
p = P('vram', 'board', ex=(0, 0, .12))
for x, y in ((.13, .60), (.13, .84), (.77, .60), (.77, .84), (.34, 1.02), (.56, 1.02)): p.box((x, y, Z0+.020), (.13, .17, .02) if y < 1 else (.17, .13, .02), 'chip', .004)
p.done()
p = P('chokes', 'board', ex=(0, 0, .12))
for i in range(5): p.box((-.90, .46+i*.115, Z0+.035), (.09, .09, .05), 'mesh', .008).box((-.90, .46+i*.115, Z0+.061), (.045, .045, .003), 'steel', 0)
for i in range(4): p.box((1.0, .52+i*.115, Z0+.035), (.09, .09, .05), 'mesh', .008).box((1.0, .52+i*.115, Z0+.061), (.045, .045, .003), 'steel', 0)
p.done()
p = P('bios_chip', 'board', ex=(0, 0, .16)).box((-.12, 1.12, Z0+.022), (.10, .08, .022), 'chip', .003).cyl((-.15, 1.14, Z0+.033), (-.15, 1.14, Z0+.034), .007, 'white', 10)
for i in range(4):
    for s in (-1, 1): p.box((-.15+i*.02, 1.12+s*.047, Z0+.014), (.009, .02, .01), 'steel', 0)
p.done()
P('cmos_battery', 'board', ex=(0, 0, .22)).cyl((-1.17, .14, Z0+.012), (-1.17, .14, Z0+.05), .11, 'steel', 32).lathe((-1.17, .14, Z0+.05), Z, [(.085, 0), (.085, .004), (.08, .006)], 'mirror', 32).tube([(-1.08, .10, Z0+.03), (-1.02, .03, Z0+.03), (-1.03, -.08, Z0+.02)], .009, 'red', 7).tube([(-1.09, .08, Z0+.03), (-1.05, .02, Z0+.03), (-1.06, -.08, Z0+.02)], .009, 'black', 7).box((-1.045, -.10, Z0+.022), (.09, .05, .03), 'white', .004).done()

# ================= COOLING =================
P('thermal_paste', 'cooling', ex=(0, 0, .28)).box((-.49, .72, Z0+.045), (.21, .13, .005), 'paste', .002).box((-.31, .72, Z0+.041), (.075, .10, .005), 'paste', .002).box((.45, .72, Z0+.045), (.18, .18, .005), 'paste', .002).done()
p = P('cold_plates', 'cooling', ex=(0, 0, .42))
for x in (-.45, .45):
    p.box((x, .72, Z0+.056), (.50, .40, .016), 'copper', .004)
    for a in (-1, 1):
        for b in (-1, 1): p.box((x+a*.27, .72+b*.21, Z0+.055), (.10, .05, .010), 'steel', .003).cyl((x+a*.30, .72+b*.21, Z0+.045), (x+a*.30, .72+b*.21, Z0+.072), .022, 'steel', 12)
p.done()
p = P('heat_pipes', 'cooling', ex=(0, 0, .60))
for y, d in ((.64, 0), (.72, .06), (.80, .12)):
    p.tube([(.72, y, Z0+.09), (-.72, y, Z0+.09), (-1.02, y+.12, Z0+.085), (-1.18, 1.22+d*.4, Z0+.06), (-1.34, 1.36+d*.5, Z0+.05), (-2.02, 1.36+d*.5, Z0+.05)] if d != .06 else [(-.72, y, Z0+.09), (.72, y, Z0+.09), (1.02, y+.12, Z0+.085), (1.18, 1.22+d*.4, Z0+.06), (1.34, 1.38, Z0+.05), (2.02, 1.38, Z0+.05)], .030, 'copper', 10, 6)
p.done()
p = P('cooling_fans', 'cooling', ex=(0, 0, .36))
for s in (-1, 1):
    c = V((s*1.65, .85, .165)); plate(p, c.x-.42, c.x+.42, .44, 1.26, .085, .012, 'plastic', .002); frame(p, c+V((0, 0, .085)), Z, .42, .42, .27, .012, 'plastic', rnd=.04)
    for a in range(40):
        t = math.radians(-215+a*250/39); p.box(c+V((math.cos(t)*.405, math.sin(t)*.395, 0)), (.012, .068, .16), 'plastic', 0, Matrix.Rotation(t, 3, 'Z'))
    p.cyl(c-V((0, 0, .06)), c+V((0, 0, .07)), .12, 'dark', 28).cyl(c+V((0, 0, .07)), c+V((0, 0, .074)), .06, 'steel', 24)
    for k in range(37): t = 2*math.pi*k/37; p.box(c+V((math.cos(t)*.24, math.sin(t)*.24, 0)), (.25, .008, .11), 'mesh', 0, Matrix.Rotation(t+.45, 3, 'Z'))
p.done()
p = P('heatsink_fins', 'cooling', ex=(0, .22, .36))
for s in (-1, 1):
    for i in range(34): p.box((s*1.65-.40+i*.0243, 1.40, .175), (.005, .20, .17), 'copper', 0)
    p.box((s*1.65, 1.40, .262), (.82, .20, .006), 'copper', 0)
p.done()

# ================= MEMORY, STORAGE, WI-FI =================
p = P('ram_slots', 'storage', ex=(0, 0, .14))
for x in (-.50, .48):
    p.box((x, .21, Z0+.035), (.94, .07, .05), 'dark', .006)
    for s in (-1, 1): p.box((x+s*.465, .04, Z0+.03), (.025, .32, .03), 'steel', .004)
p.done()
p = P('ram', 'storage', ex=(0, -.12, .42))
for x in (-.50, .48):
    p.box((x, .02, Z0+.045), (.90, .36, .012), 'pcb', .002)
    for i in range(4): p.box((x-.33+i*.22, .02, Z0+.056), (.15, .20, .014), 'chip', .003)
    for i in range(38): p.box((x-.42+i*.0227, .185, Z0+.052), (.012, .028, .002), 'gold', 0)
    p.box((x, -.125, Z0+.052), (.4, .05, .002), 'white', 0)
p.done()
p = P('m2_slot', 'storage', ex=(0, 0, .14)).box((1.03, .02, Z0+.03), (.05, .29, .04), 'dark', .005).cyl((2.03, .02, Z0+.01), (2.03, .02, Z0+.035), .03, 'gold', 14); p.done()
p = P('nvme_ssd', 'storage', ex=(.0, 0, .42)).box((1.53, .02, Z0+.040), (.98, .27, .010), 'pcb2', .002)
for x, w, m in ((1.25, .16, 'steel'), (1.50, .22, 'chip'), (1.80, .22, 'chip')): p.box((x, .02, Z0+.052), (w, .19, .015), m, .003)
for i in range(9): p.box((1.07, -.075+i*.024, Z0+.046), (.03, .013, .002), 'gold', 0)
p.done()
p = P('wifi_card', 'storage', ex=(0, 0, .42)).box((-1.60, .04, Z0+.035), (.40, .28, .010), 'pcb2', .002).box((-1.63, .04, Z0+.047), (.27, .22, .016), 'steel', .005)
for i in range(8): p.box((-1.415, -.05+i*.026, Z0+.041), (.03, .013, .002), 'gold', 0)
for y in (-.03, .11): p.lathe((-1.785, y, Z0+.040), Z, [(.008, 0), (.018, 0), (.018, .010), (.008, .010)], 'gold', 14)
p.done()

# ================= BATTERY AND SOUND =================
p = P('battery', 'power', ex=(0, -.55, .05))
for i in range(4): p.box((-1.155+i*.77, -.95, .165), (.75, .98, .17), 'dark', .02)
p.box((0, -.435, .165), (3.0, .05, .15), 'black', .008).box((0, -.95, .252), (1.3, .5, .002), 'white', 0).box((0, -.80, .254), (1.3, .10, .002), 'orange', 0)
for i in range(4): p.box((-.05, -.93-i*.06, .254), (.9-i*.1, .015, .002), 'dark', 0)
p.done()
p = P('battery_connector', 'power', ex=(0, -.12, .42)).box((-.05, -.225, Z0+.035), (.30, .08, .05), 'white', .006)
for i in range(6): p.tube([(-.16+i*.044, -.26, Z0+.045), (-.16+i*.044, -.33, Z0+.075), (-.16+i*.044, -.43, Z0+.06)], .013, ('red', 'red', 'yellow', 'white', 'black', 'black')[i], 7)
p.done()
p = P('speakers', 'power', ex=(0, -.55, .22))
for s in (-1, 1): p.box((s*1.93, -.95, .165), (.62, .95, .16), 'black', .03).box((s*1.93, -.78, .248), (.40, .52, .008), 'steel', .004).box((s*1.93, -.78, .253), (.30, .42, .006), 'mesh', .003)
p.done()

# ================= PORTS =================
def sock(p, s, y, w, h, m='steel', tongue=None, z=.18):
    x = s*2.25; p.box((x, y, z), (.21, w, h), m, .006).box((s*2.357, y, z), (.004, w-.025, h-.025), 'black', 0)
    if tongue: p.box((s*2.360, y, z), (.004, w-.06, .016), tongue, 0)
    return p
p = sock(P('charging_port', 'ports', ex=(-.62, 0, 0)), -1, 1.05, .16, .14, 'black'); p.lathe((-2.358, 1.05, .18), (-1, 0, 0), [(.03, 0), (.055, 0), (.055, .006), (.03, .006)], 'steel', 24).cyl((-2.35, 1.05, .18), (-2.366, 1.05, .18), .012, 'gold', 12).done()
sock(P('hdmi_port', 'ports', ex=(-.62, 0, 0)), -1, .78, .21, .085, 'steel', 'gold').done()
p = P('usb_c_ports', 'ports', ex=(-.62, 0, 0))
for y in (.50, .30): sock(p, -1, y, .13, .06, 'steel', 'dark')
p.done()
p = P('usb_a_ports', 'ports', ex=(.62, 0, 0))
for y in (.98, .70): sock(p, 1, y, .20, .10, 'steel', 'blue')
p.done()
P('headphone_jack', 'ports', ex=(.62, 0, 0)).box((2.25, .45, .18), (.20, .11, .11), 'black', .006).lathe((2.35, .45, .18), X, [(.026, 0), (.046, 0), (.046, .010), (.026, .010)], 'steel', 20).cyl((2.35, .45, .18), (2.357, .45, .18), .026, 'black', 16).done()
sock(P('sd_slot', 'ports', ex=(.62, 0, 0)), 1, -.02, .36, .055, 'steel', 'gold').done()
P('lock_slot', 'ports', ex=(.62, 0, 0)).box((2.30, 1.30, .18), (.10, .13, .10), 'steel', .006).box((2.357, 1.30, .18), (.006, .075, .038), 'black', 0).done()
p = P('io_board', 'ports', ex=(.42, 0, .0)); plate(p, 2.09, 2.33, .36, 1.12, .115, .016, 'pcb2', .002); p.box((2.115, .55, .13), (.04, .22, .02), 'cream', .003)
for i in range(12): p.box((rnd.uniform(2.11, 2.3), rnd.uniform(.4, 1.1), .127), (.02, .03, .01), rnd.choice(('chip', 'steel', 'cream')), 0)
p.done()

# ================= SCREEN =================
TILT = math.radians(20); U = V((0, math.sin(TILT), math.cos(TILT))); BK = V((0, math.cos(TILT), -math.sin(TILT))); H = V((0, 1.56, .36)); R = Matrix((V(X), BK, U)).transposed()
def s(x, h, t=0): return H+V((x, 0, 0))+U*h-BK*t                    # t = distance towards the user
def out(k, up=0): v = -BK*k+U*up; return (v.x, v.y, v.z)
SW, SH = 4.7, 3.05
P('lid', 'screen', ex=out(-.45)).box(s(0, SH/2+.02, -.055), (SW, .025, SH), 'alu', .010, R).box(s(0, SH-.0, -.03), (SW, .06, .025), 'alu', .006, R).box(s(-2.337, SH/2+.02, -.03), (.024, .06, SH), 'alu', .006, R).box(s(2.337, SH/2+.02, -.03), (.024, .06, SH), 'alu', .006, R).done()
P('backlight', 'screen', ex=out(.30)).box(s(0, 1.56, -.028), (4.42, .010, 2.72), 'glow', .002, R).box(s(0, .19, -.026), (4.42, .018, .035), 'pcb', .002, R).done()
p = P('screen', 'screen', ex=out(.75)).box(s(0, 1.56, -.010), (4.44, .016, 2.74), 'black', .002, R).box(s(0, 1.58, .000), (4.36, .004, 2.62), 'panel', 0, R)
p.box(s(0, .33, .005), (4.36, .002, .12), 'panel2', 0, R)
for i, m in enumerate(('white', 'yellow', 'green', 'red', 'cream')): p.box(s(-.28+i*.14, .33, .009), (.075, .002, .075), m, 0, R)
p.box(s(-.55, 1.75, .005), (2.0, .002, 1.3), 'white', 0, R).box(s(-.55, 2.33, .009), (2.0, .002, .14), 'panel2', 0, R)
for i in range(6): p.box(s(-.95+(-.0 if i % 2 else .1), 2.05-i*.15, .009), (.85 if i % 2 else 1.05, .002, .035), 'dark', 0, R)
p.done()
p = P('bezel', 'screen', ex=out(1.2))
for a, b, w, h in ((0, SH-.035, SW, .11), (0, .15, SW, .26), (-2.265, 1.55, .17, 2.75), (2.265, 1.55, .17, 2.75)): p.box(s(a, b, .012), (w, .014, h), 'rubber', .003, R)
p.done()
P('webcam', 'screen', ex=out(1.45)).box(s(0, SH-.035, .010), (.22, .03, .07), 'pcb', .003, R).cyl(s(0, SH-.035, .015), s(0, SH-.035, .030), .032, 'dark', 24).cyl(s(0, SH-.035, .030), s(0, SH-.035, .033), .018, 'mirror', 20).cyl(s(.075, SH-.035, .02), s(.075, SH-.035, .028), .008, 'green', 10).done()
p = P('microphones', 'screen', ex=out(1.45))
for x in (-.42, .42): p.box(s(x, SH-.035, .012), (.12, .025, .05), 'gold', .003, R).cyl(s(x, SH-.035, .02), s(x, SH-.035, .027), .010, 'black', 12)
p.done()
p = P('hinges', 'screen', ex=(0, .30, 0))
for q in (-1, 1): p.cyl((q*1.55, 1.56, .36), (q*2.0, 1.56, .36), .045, 'steel', 20).box((q*1.72, 1.44, .30), (.30, .26, .02), 'steel', .004).box(s(q*1.72, .22, -.036), (.10, .014, .42), 'steel', .004, R)
p.done()
p = P('display_cable', 'screen', ex=(0, .18, .12)); ribbon(p, [(.62, 1.14, Z0+.03), (.62, 1.32, .20), (.66, 1.52, .30), s(.70, .06, -.040), s(.62, .20, -.042), s(.30, .34, -.042)], 7, (.022, 0, 0), .010, 'black'); p.box((.62, 1.11, Z0+.03), (.22, .06, .035), 'steel', .004).box(s(.28, .36, -.040), (.26, .02, .06), 'steel', .003, R).done()
p = P('wifi_antennas', 'screen', ex=out(.02, .25))
for q in (-1, 1): p.box(s(q*1.45, SH-.09, -.036), (.55, .010, .09), 'gold', .002, R).box(s(q*1.45, SH-.09, -.030), (.40, .006, .025), 'black', 0, R)
p.done()
p = P('antenna_cables', 'storage', ex=(0, .10, .30))
for q, y, m in ((-1, .11, 'white'), (1, -.03, 'dark')): p.tube([(-1.785, y, Z0+.055), (-1.95, y+.06, Z0+.05), (-1.18, .40, .115), (-1.18, 1.05, .115), (-1.22, 1.32, .13), (-1.45+q*.03, 1.50, .28), s(-1.42+q*.04, .10, -.042), s(-2.24+q*.02, .30, -.042), s(-2.24+q*.02, SH-.16, -.042), s(q*1.45-.25*0, SH-.12, -.042)], .011, m, 7, smooth=False)
p.done()
save('laptop')
