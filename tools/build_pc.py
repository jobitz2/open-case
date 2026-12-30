"""Builds model/build/pc.glb, the desktop. Every part is modelled here.
Run: blender -b --factory-startup -P tools/build_pc.py -- <repo dir>
Units: 1 = 10 cm. Blender axes: front = -Y, glass side = -X, up = Z. Exported as glTF (Y up, front = +Z)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
COVERS |= {'case_frame', 'glass_panel', 'side_panel', 'front_panel', 'dust_filter', 'psu_shroud'}

# ---------- helpers for this model ----------
BX, BY, BZ = .70, 2.12, 4.40           # motherboard: face at x = BX, rear edge y = BY, top edge z = BZ
def at(u, v, h=0): return V((BX-h, BY-u, BZ-v))                    # u from the rear edge, v down from the top, h out from the board
def on(p, u, v, h, du, dv, dh, m, bev=.008): return p.box(at(u, v, h+dh/2), (dh, du, dv), m, bev)
# ================= MOTHERBOARD =================
p = P('motherboard', 'board', ex=(0, 0, 0)).box((BX+.01, BY-1.22, BZ-1.525), (.02, 2.44, 3.05), 'pcb', .004)
for u, v in ((.1, .1), (1.6, .1), (2.35, .1), (.1, 1.62), (1.6, 1.62), (2.35, 1.62), (.1, 2.95), (1.6, 2.95), (2.35, 2.95)): p.lathe(at(u, v), (-1, 0, 0), [(.04, 0), (.04, .006), (.03, .006)], 'gold', 16)
import random; rnd = random.Random(4)
for i in range(150):                                                # tiny surface parts
    u, v = rnd.uniform(.12, 2.3), rnd.uniform(.1, 2.95)
    if .5 < u < 1.42 and .42 < v < 1.3: continue
    a, b = rnd.choice(((.02, .035), (.035, .02), (.05, .03))); on(p, u, v, 0, a, b, .012, rnd.choice(('steel', 'cream', 'chip', 'chip', 'copper')), 0)
for i in range(16): p.box(at(1.42+(i % 4)*.012, .55+i*.028, .001), (.002, .10, .006), 'gold', 0)
p.done()
p = P('cpu_socket', 'board', ex=(-.45, 0, 0)); on(p, .95, .86, 0, .52, .56, .035, 'cream', .006); on(p, .95, .86, .035, .42, .42, .012, 'black', 0)
for i in range(18):
    for j in range(18):
        if not (6 < i < 11 and 6 < j < 11): on(p, .95-.187+i*.022, .86-.187+j*.022, .046, .009, .009, .006, 'gold', 0)
for s in (-1, 1): on(p, .95+s*.245, .86, .035, .03, .52, .03, 'steel', .005); on(p, .95, .86+s*.255, .035, .5, .03, .03, 'steel', .005)
p.tube([at(1.235, .62, .05), at(1.235, 1.13, .05), at(1.27, 1.15, .06)], .009, 'steel', 8, 4).done()
DIMM = [1.56, 1.65, 1.74, 1.83]
p = P('ram_slots', 'board', ex=(-.35, 0, 0))
for i, u in enumerate(DIMM):
    m = 'dark' if i % 2 else 'blue'
    for s in (-1, 1): on(p, u+s*.021, .92, 0, .014, 1.36, .07, m, .003)
    on(p, u, .92, 0, .03, 1.36, .02, 'black', 0)
    for s in (-1, 1): on(p, u, .92+s*.70, 0, .05, .06, .12, 'cream', .008)
p.done()
def pcie(p, v, L, m):
    for s in (-1, 1): on(p, .52+L/2, v+s*.024, 0, L, .018, .11, m, .003)
    on(p, .52+L/2, v, 0, L, .03, .03, 'black', 0); on(p, .52+L+.01, v, 0, .02, .066, .11, m, .003)
    for i in range(int(L/.03)): on(p, .535+i*.03, v-.008, .03, .008, .006, .05, 'gold', 0)
    return p
p = pcie(P('pcie_x16_slot', 'board', ex=(-.35, 0, 0)), 1.74, .89, 'steel'); on(p, 1.47, 1.74, 0, .06, .07, .13, 'cream', .008); p.done()
pcie(P('pcie_x1_slot', 'board', ex=(-.35, 0, 0)), 2.62, .25, 'dark').done()
p = P('m2_slot', 'board', ex=(-.22, 0, 0)); on(p, 1.50, 2.12, 0, .06, .24, .045, 'dark', .006)
for i in range(10): on(p, 1.475, 2.03+i*.02, .015, .012, .008, .02, 'gold', 0)
p.cyl(at(.64, 2.12), at(.64, 2.12, .03), .03, 'gold', 14).done()
p = P('sata_ports', 'board', ex=(-.35, 0, 0))
for i in range(4): on(p, 2.33, 2.02+i*.13, 0, .18, .10, .10, 'dark', .008); p.box(at(2.422, 2.02+i*.13, .05), (.06, .004, .07), 'black', 0); p.box(at(2.424, 2.02+i*.13, .045), (.014, .006, .055), 'gold', 0)
p.done()
p = P('chipset', 'board', ex=(-.50, 0, 0)); on(p, 1.92, 2.28, 0, .30, .30, .02, 'chip', .003); on(p, 1.92, 2.28, .02, .42, .42, .06, 'alu', .02)
for i in range(6): on(p, 1.92, 2.13+i*.06, .08, .38, .022, .025, 'alu', .004)
p.done()
p = P('vrm_heatsink', 'board', ex=(-.55, 0, 0)); on(p, .43, .80, .05, .17, .86, .16, 'alu', .02); on(p, .98, .24, .05, .86, .17, .16, 'alu', .02)
for i in range(7): on(p, .43, .44+i*.12, .21, .17, .05, .05, 'alu', .008); on(p, .62+i*.12, .24, .21, .05, .17, .05, 'alu', .008)
p.done()
p = P('chokes', 'board', ex=(-.30, 0, 0))
for i in range(6): on(p, .60, .50+i*.125, 0, .10, .10, .08, 'mesh', .012); on(p, .60, .50+i*.125, .08, .05, .05, .003, 'steel', 0)
for i in range(5): on(p, .72+i*.125, .40, 0, .10, .10, .08, 'mesh', .012); on(p, .72+i*.125, .40, .08, .05, .05, .003, 'steel', 0)
p.done()
p = P('capacitors', 'board', ex=(-.30, 0, 0))
for u, v in [(1.32, .55+i*.11) for i in range(6)]+[(1.0+i*.1, 1.42) for i in range(4)]+[(.3, 2.0+i*.12) for i in range(4)]+[(.35, 2.6), (.35, 2.72), (2.2, 1.65), (2.2, 1.77)]:
    p.lathe(at(u, v), (-1, 0, 0), [(.036, 0), (.040, .008), (.040, .115), (.036, .12)], 'steel', 16).lathe(at(u, v), (-1, 0, 0), [(.041, .004), (.041, .018)], 'dark', 16)
p.done()
P('cmos_battery', 'board', ex=(-.40, 0, 0)).cyl(at(1.25, 2.62), at(1.25, 2.62, .03), .125, 'dark', 32).lathe(at(1.25, 2.62, .02), (-1, 0, 0), [(.10, 0), (.10, .026), (.092, .032)], 'mirror', 36).done()
p = P('bios_chip', 'board', ex=(-.32, 0, 0)); on(p, 1.62, 2.72, .008, .08, .06, .022, 'chip', .004); p.cyl(at(1.595, 2.705, .03), at(1.595, 2.705, .031), .006, 'white', 10)
for i in range(4):
    for s in (-1, 1): on(p, 1.59+i*.02, 2.72+s*.038, 0, .008, .022, .012, 'steel', 0)
p.done()
def header(p, u, v, nu, nv, s, h, m, inner='black'):
    on(p, u, v, 0, nu*s+.03, nv*s+.03, h, m, .006)
    for i in range(nu):
        for j in range(nv): on(p, u+(i-(nu-1)/2)*s, v+(j-(nv-1)/2)*s, h, s*.7, s*.7, .002, inner, 0)
    return p
header(P('atx_connector', 'board', ex=(-.35, 0, 0)), 2.34, .98, 2, 12, .042, .13, 'cream').done()
header(P('cpu_power_connector', 'board', ex=(-.35, 0, 0)), .30, .10, 4, 2, .042, .13, 'dark').done()
def pins(p, u, v, nu, nv, m='gold'):
    on(p, u, v, 0, nu*.03, nv*.03, .02, 'black', .002)
    for i in range(nu):
        for j in range(nv): on(p, u+(i-(nu-1)/2)*.03, v+(j-(nv-1)/2)*.03, 0, .008, .008, .075, m, 0)
    return p
pins(P('front_panel_header', 'board', ex=(-.35, 0, 0)), 2.15, 2.95, 5, 2).done()
p = P('usb_header', 'board', ex=(-.35, 0, 0)); on(p, 2.34, 1.80, 0, .08, .34, .11, 'blue', .008); on(p, 2.34, 1.80, .11, .05, .30, .002, 'black', 0); p.done()
p = pins(P('fan_header', 'board', ex=(-.35, 0, 0)), 1.40, .13, 4, 1, 'steel'); on(p, 1.40, .155, 0, .10, .010, .06, 'cream', .002); p.done()
p = P('audio_chip', 'board', ex=(-.32, 0, 0)); on(p, .22, 2.36, .004, .11, .11, .02, 'chip', .004)
for i in range(6):
    for s in (-1, 1): on(p, .182+i*.015, 2.36+s*.06, 0, .006, .014, .01, 'steel', 0); on(p, .22+s*.06, 2.322+i*.015, 0, .014, .006, .01, 'steel', 0)
p.done()

# ================= PORTS (rear) =================
ey = 2.17
p = P('usb_a_ports', 'ports', ex=(0, .75, 0))
for z in (4.22, 4.08): port(p, ey, (.53, z), (.29, .11), 'steel', 'blue')
for z in (3.53, 3.39): port(p, ey, (.53, z), (.29, .11), 'steel', 'blue')
p.done()
p = P('usb_c_port', 'ports', ex=(0, .75, 0)); c = V((.53, ey-.12, 3.92))
def stadium(w, h, y): return [V((c.x+math.copysign(w/2-h/2, math.cos(a))+h/2*math.cos(a), y, c.z+h/2*math.sin(a))) for a in [2*math.pi*(k+.5)/24 for k in range(24)]]
p._faces([stadium(.18, .07, ey-.2), stadium(.18, .07, ey)], 'steel'); p._faces([stadium(.155, .048, ey-.01), stadium(.155, .048, ey+.003)], 'black'); p.box((c.x, ey+.004, c.z), (.10, .006, .012), 'dark', 0).done()
p = P('ethernet_port', 'ports', ex=(0, .75, 0)).box((.53, ey-.15, 3.72), (.33, .30, .24), 'steel', .01).box((.53, ey+.001, 3.72), (.24, .006, .16), 'black', 0).box((.53, ey+.002, 3.625), (.11, .006, .04), 'black', 0)
for i in range(8): p.box((.53-.07+i*.02, ey+.004, 3.785), (.008, .006, .03), 'gold', 0)
p.box((.40, ey+.003, 3.82), (.04, .006, .02), 'green', 0).box((.66, ey+.003, 3.82), (.04, .006, .02), 'yellow', 0).done()
p = P('audio_jacks', 'ports', ex=(0, .75, 0))
for i, m in enumerate(('blue', 'green', 'red')): z = 2.90+i*.14; p.box((.53, ey-.13, z), (.13, .26, .13), 'dark', .008).lathe((.53, ey-.004, z), Y, [(.024, 0), (.05, 0), (.05, .012), (.024, .012)], m, 20).cyl((.53, ey, z), (.53, ey+.006, z), .022, 'black', 16)
p.done()
p = P('wifi_antennas', 'ports', ex=(0, 1.0, 0))
for x in (.42, .62): p.cyl((x, ey-.12, 3.29), (x, ey+.06, 3.29), .028, 'gold', 16).cyl((x, ey+.05, 3.29), (x, ey+.14, 3.29), .042, 'black', 18).tube([(x, ey+.14, 3.29), (x+(x-.52)*.3, ey+.19, 3.36), (x+(x-.52)*2.2, ey+.21, 4.25)], [.045, .042, .035], 'black', 12)
p.done()
p = P('io_shield', 'ports', ex=(0, .42, 0))
for x in (.31, .735): p.box((x, 2.185, 3.56), (.03, .012, 1.62), 'steel', .003)
for z in (4.36, 4.15, 4.01, 3.86, 3.59, 3.46, 3.32, 3.25, 2.76): p.box((.52, 2.185, z), (.45, .012, .018 if z not in (4.36, 2.76) else .04), 'steel', .002)
p.done()

# ================= PROCESSOR AND COOLING =================
p = P('cpu', 'cooling', ex=(-.85, 0, 0)); on(p, .95, .86, .055, .40, .40, .014, 'green', .003); on(p, .95, .86, .069, .33, .33, .028, 'steel', .014); on(p, .95, .86, .097, .16, .02, .001, 'mesh', 0); on(p, .95, .90, .097, .20, .012, .001, 'mesh', 0)
for i in range(9): on(p, .80+i*.036, .675, .069, .014, .010, .004, 'gold', 0)
p.done()
P('thermal_paste', 'cooling', ex=(-1.15, 0, 0)).lathe(at(.95, .86, .098), (-1, 0, 0), [(.13, 0), (.12, .010), (.05, .016)], 'paste', 26).done()
U0 = [.80, .90, 1.0, 1.10]
p = P('cpu_heatsink', 'cooling', ex=(-2.0, 0, 0))
for i in range(30): on(p, .95, .86, .52+i*.034, .46, 1.20, .006, 'alu', 0)
on(p, .95, .86, 1.545, .46, 1.20, .02, 'dark', .008); on(p, .95, .86, .115, .42, .42, .05, 'copper', .01); on(p, .95, .86, .20, .40, .40, .05, 'alu', .01); p.done()
p = P('heat_pipes', 'cooling', ex=(-1.55, 0, 0))
for u in U0: p.tube([at(u, .36, 1.50), at(u, .36, 1.0), at(u, .37, .48), at(u, .52, .24), at(u, .70, .183), at(u, .86, .18), at(u, 1.02, .183), at(u, 1.20, .24), at(u, 1.35, .48), at(u, 1.36, 1.0), at(u, 1.36, 1.50)], .028, 'copper', 10, 5)
p.done()
p = P('cooler_bracket', 'cooling', ex=(-1.35, 0, 0))
for s in (-1, 1):
    on(p, .95+s*.30, .86, .10, .05, .86, .02, 'steel', .006)
    for t in (-1, 1): p.cyl(at(.95+s*.30, .86+t*.38, 0), at(.95+s*.30, .86+t*.38, .16), .028, 'steel', 14).cyl(at(.95+s*.30, .86+t*.38, .12), at(.95+s*.30, .86+t*.38, .17), .042, 'dark', 16)
on(p, .95, .86, .25, .66, .05, .02, 'steel', .006); p.done()
fan(P('cpu_fan', 'cooling', ex=(-2.0, -.60, 0)), at(1.32, .86, 1.03), Y, 1.18, .24, 'plastic', 'cream').done()
fan(P('case_fans', 'cooling', 'intake_upper', (0, -.65, 0)), (-.12, -1.92, 3.48), Y, 1.38, .25).done()
fan(P('case_fans', 'cooling', 'intake_lower', (0, -.65, 0)), (-.12, -1.92, 2.02), Y, 1.38, .25).done()
fan(P('case_fans', 'cooling', 'exhaust', (0, .85, 0)), (-.36, 2.0, 3.55), Y, 1.18, .25).done()

# ================= GRAPHICS CARD (lies flat, fans down) =================
gz = BZ-1.74; GX = -2.45; FY = (1.50, .62, -.26)
p = P('graphics_card', 'gpu', 'shroud', (GX, 0, -.95))
for y in FY: frame(p, (.0, y, gz-.50), Z, .56, .44, .405, .05, 'dark', rnd=.02)
p.box((-.555, .62, gz-.25), (.03, 2.64, .50), 'dark', .01).box((.555, .62, gz-.27), (.03, 2.64, .44), 'dark', .01).box((0, -.70, gz-.25), (1.12, .03, .50), 'dark', .01).box((-.573, 1.1, gz-.20), (.006, .8, .05), 'steel', 0).box((-.573, .2, gz-.20), (.006, .5, .02), 'red', 0).done()
p = P('graphics_card', 'gpu', 'board', (GX, 0, .12)).box((.05, .72, gz), (1.12, 2.72, .018), 'pcb2', .004)
for i in range(70):
    x, y = rnd.uniform(-.48, .55), rnd.uniform(-.55, 2.0); p.box((x, y, gz-.014), (.03, .02, .012), rnd.choice(('steel', 'cream', 'chip')), 0)
p.done()
P('graphics_card', 'gpu', 'bracket', (GX, .30, .12)).box((.03, 2.165, gz-.20), (1.42, .014, .56), 'steel', .004).box((.70, 2.12, gz-.20), (.10, .10, .54), 'steel', .004).done()
p = P('gpu_backplate', 'gpu', ex=(GX, 0, .62)).box((.02, .70, gz+.045), (1.10, 2.66, .02), 'case', .008)
for i in range(7): p.box((-.05, -.42+i*.05, gz+.057), (.6, .018, .003), 'black', 0)
for x in (-.45, .45):
    for y in (-.5, .7, 1.9): p.cyl((x, y, gz+.053), (x, y, gz+.062), .025, 'steel', 12)
p.done()
p = P('gpu_chip', 'gpu', ex=(GX, 0, -.22)).box((.05, 1.0, gz-.018), (.42, .42, .018), 'green', .004).box((.05, 1.0, gz-.036), (.26, .26, .02), 'mirror', .004)
for i in range(8):
    for s in (-1, 1): p.box((.05-.16+i*.045, 1.0+s*.175, gz-.030), (.02, .014, .008), 'cream', 0)
p.done()
p = P('vram', 'gpu', ex=(GX, 0, -.14))
for x, y in [(.05+dx, 1.0+dy) for dx, dy in ((-.36, -.2), (-.36, .02), (-.36, .24), (.36, -.2), (.36, .02), (.36, .24), (-.12, -.38), (.12, -.38))]: p.box((x, y, gz-.022), (.13, .16, .024), 'chip', .004)
p.done()
p = P('gpu_heatsink', 'gpu', ex=(GX, 0, -.55)).box((.05, 1.0, gz-.065), (.44, .5, .035), 'copper', .006)
for i in range(66): p.box((.0, -.62+i*.039, gz-.27), (1.02, .007, .32), 'alu', 0)
for x in (-.32, -.12, .10, .30): p.tube([(x, -.6, gz-.30), (x, .3, gz-.28), (x*.5+.05, .85, gz-.105), (x*.5+.05, 1.15, gz-.105), (x, 1.6, gz-.28), (x, 1.92, gz-.30)], .026, 'copper', 8, 5)
p.done()
p = P('gpu_fans', 'gpu', ex=(GX, 0, -1.42))
for y in FY: rotor(p, (0, y, gz-.485), Z, .39, .07, 'mesh', 11, 'plastic', .5); p.cyl((0, y, gz-.525), (0, y, gz-.515), .10, 'steel', 24)
p.done()
p = P('gpu_edge_connector', 'gpu', ex=(GX+.30, 0, .12)).box((.655, 1.155, gz), (.075, .89, .014), 'pcb2', 0)
for i in range(40):
    if i != 6:
        for s in (-1, 1): p.box((.660, 1.58-i*.0218, gz+s*.008), (.06, .013, .003), 'gold', 0)
p.done()
p = P('gpu_power_connector', 'gpu', ex=(GX-.30, 0, .12)).box((-.50, .02, gz-.07), (.13, .36, .12), 'black', .008)
for i in range(8):
    for j in (-1, 1): p.box((-.566, -.13+i*.043, gz-.07+j*.026), (.004, .026, .03), 'mesh', 0)
p.done()
p = P('hdmi_port', 'ports', ex=(GX, 1.05, .12)); port(p, 2.18, (-.44, gz-.10), (.17, .075), 'steel', 'gold'); p.done()
p = P('displayport', 'ports', ex=(GX, 1.05, .12))
for x in (-.17, .08, .33): port(p, 2.18, (x, gz-.10), (.18, .075), 'steel', 'gold'); p.box((x+.08, 2.185, gz-.13), (.03, .008, .03), 'steel', 0)
p.done()

# ================= MEMORY AND STORAGE =================
p = P('ram', 'storage', ex=(-1.15, -.10, 0))
for u in (DIMM[1], DIMM[3]):
    on(p, u, .92, .03, .013, 1.33, .30, 'pcb', .003)
    for i in range(8):
        for s in (-1, 1): on(p, u+s*.012, .92-.56+i*.16, .12, .012, .105, .13, 'chip', .003)
    for i in range(52): on(p, u-.0075, .92-.64+i*.025, .032, .002, .015, .035, 'gold', 0)
    on(p, u-.0195, .92, .15, .002, .34, .07, 'white', 0)
p.done()
p = P('nvme_ssd', 'storage', ex=(-.60, 0, 0)); on(p, 1.07, 2.12, .03, .80, .22, .010, 'pcb2', .002)
for u, a, m in ((.82, .16, 'chip'), (1.02, .16, 'chip'), (1.24, .12, 'steel'), (1.38, .08, 'chip')): on(p, u, 2.12, .04, a, .15, .014, m, .003)
for i in range(9): on(p, 1.455, 2.04+i*.02, .040, .03, .012, .002, 'gold', 0)
p.done()
p = P('m2_heatsink', 'storage', ex=(-.95, 0, 0)); on(p, 1.03, 2.12, .062, .84, .28, .03, 'alu', .01)
for i in range(7): on(p, 1.03, 2.01+i*.036, .092, .80, .014, .025, 'alu', .003)
p.done()
HX = -.05; HY = -1.02; HZ = .36
P('sata_ssd', 'storage', ex=(-1.9, 0, .10)).box((HX, HY+.15, .80), (.70, 1.0, .07), 'case', .012).box((HX, HY+.15, .837), (.5, .55, .002), 'white', 0).box((HX, HY+.15, .839), (.5, .14, .002), 'blue', 0).box((HX-.10, HY+.652, .795), (.36, .02, .04), 'black', 0).done()
p = P('hard_drive', 'storage', 'body', (-1.9, 0, 0)).box((HX, HY, HZ-.09), (1.01, 1.46, .05), 'alu', .015)
for s in (-1, 1): p.box((HX+s*.485, HY, HZ), (.04, 1.46, .22), 'alu', .01).box((HX, HY+s*.71, HZ), (1.0, .04, .22), 'alu', .01)
p.box((HX, HY+.735, HZ-.05), (.7, .02, .08), 'black', .004).box((HX, HY, HZ-.12), (.7, .9, .012), 'pcb', .003).done()
P('hard_drive', 'storage', 'lid', (-1.9, 0, .62)).box((HX, HY, HZ+.12), (1.01, 1.46, .02), 'steel', .008).box((HX, HY-.1, HZ+.132), (.7, .8, .003), 'white', 0).box((HX, HY+.1, HZ+.134), (.7, .12, .003), 'green', 0).bolts([(HX+a*.45, HY+b*.67, HZ+.13) for a in (-1, 1) for b in (-1, 0, 1)], Z, .025, .008).done()
p = P('platters', 'storage', ex=(-1.9, 0, .30)); py = HY-.20
for z in (-.03, .03): p.lathe((HX, py, HZ+z), Z, [(.10, 0), (.445, 0), (.445, .012), (.10, .012)], 'mirror', 56)
p.done()
P('spindle_motor', 'storage', ex=(-1.9, 0, .10)).cyl((HX, py, HZ-.06), (HX, py, HZ+.07), .11, 'steel', 32).cyl((HX, py, HZ+.07), (HX, py, HZ+.085), .075, 'alu', 28).bolts([(HX+.05*math.cos(a), py+.05*math.sin(a), HZ+.085) for a in [k*1.047 for k in range(6)]], Z, .010, .005).done()
p = P('actuator_arm', 'storage', ex=(-1.9, 0, .46)); piv = V((HX+.32, HY+.46, HZ)); tip = V((HX+.10, py+.13, HZ))
p.cyl(piv+V((0, 0, -.07)), piv+V((0, 0, .075)), .065, 'steel', 24)
for z in (-.052, .0, .055): p.tube([piv+V((0, 0, z)), piv.lerp(tip, .55)+V((0, 0, z)), tip+V((0, 0, z))], [.035, .028, .02, .012], 'alu', 8, smooth=False).box(tip+V((0, 0, z)), (.035, .035, .014), 'chip', .002)
b2 = piv+(piv-tip).normalized()*.17; p.box(b2, (.24, .14, .05), 'copper', .02).done()
p = P('drive_cage', 'storage', ex=(-1.0, -.35, -.05))
for s in (-1, 1):
    x = HX+s*.56
    for y in (-1.68, -.36): p.box((x, y, .56), (.02, .10, .78), 'mesh', .004)
    for z in (.20, .62, .93): p.box((x, -1.02, z), (.02, 1.42, .05), 'mesh', .004)
for z in (.19, .70): p.box((HX, -1.68, z), (1.12, .06, .02), 'mesh', .003).box((HX, -.36, z), (1.12, .06, .02), 'mesh', .003)
p.done()

# ================= POWER AND CABLES =================
p = P('power_supply', 'power', ex=(0, .85, 0)); pc = V((0, 1.42, .63))
p.box(pc+V((0, 0, .42)), (1.5, 1.46, .02), 'case', .006)
for s in (-1, 1): p.box(pc+V((s*.74, 0, 0)), (.02, 1.46, .84), 'case', .006)
p.box(pc+V((0, -.72, 0)), (1.5, .02, .84), 'case', .006).box(pc+V((.0, .72, 0)), (1.5, .02, .84), 'case', .006); frame(p, pc+V((0, 0, -.42)), Z, .75, .73, .62, .02, 'case', rnd=.01)
for r in (.16, .30, .44, .58): p._faces([[pc+V((q*math.cos(a), q*math.sin(a), h)) for q, h in ((r, -.425), (r+.012, -.425), (r+.012, -.415), (r, -.415))] for a in [2*math.pi*k/40 for k in range(40)]], 'steel', close=True)
for i in range(9):
    for j in range(5): p.box(pc+V((-.62+i*.085, .732, -.26+j*.13)), (.055, .004, .085), 'black', 0)
p.box(pc+V((-.752, 0, 0)), (.004, .9, .4), 'white', 0).box(pc+V((-.755, 0, .08)), (.004, .9, .08), 'orange', 0); p.done()
rotor(P('psu_fan', 'power', ex=(-1.9, .55, 0)), pc+V((0, 0, -.30)), Z, .58, .20, 'mesh', 9).done()
p = P('transformer', 'power', ex=(-1.9, .55, .30)).box(pc+V((.12, .1, .12)), (.36, .30, .30), 'yellow', .02).box(pc+V((.12, .1, .12)), (.40, .16, .36), 'mesh', .01).box(pc+V((.12, .1, -.05)), (.42, .36, .03), 'black', .006).box(pc+V((.45, .15, .05)), (.10, .5, .26), 'alu', .006).box(pc+V((-.33, .15, .05)), (.08, .5, .26), 'alu', .006); p.done()
P('power_inlet', 'power', ex=(0, 1.35, 0)).box(pc+V((.42, .70, .10)), (.30, .12, .22), 'black', .02).box(pc+V((.42, .765, .10)), (.23, .008, .15), 'dark', 0).box(pc+V((.42, .77, .13)), (.018, .02, .045), 'steel', 0).box(pc+V((.36, .77, .08)), (.018, .02, .045), 'steel', 0).box(pc+V((.48, .77, .08)), (.018, .02, .045), 'steel', 0).done()
P('power_switch', 'power', ex=(0, 1.35, 0)).box(pc+V((.42, .72, -.18)), (.22, .08, .15), 'black', .012).box(pc+V((.42, .765, -.18)), (.16, .03, .10), 'red', .01, Matrix.Rotation(.18, 3, 'Z')).box(pc+V((.38, .784, -.18)), (.006, .004, .05), 'white', 0).done()
c = at(2.34, .98, .20); p = P('atx_cable', 'power', ex=(-.75, -.45, 0)).box(c, (.13, .11, .54), 'black', .01)
ribbon(p, [c+V((-.05, 0, 0)), c+V((-.16, -.06, 0)), c+V((-.14, -.26, 0)), c+V((.10, -.36, -.05)), (.90, -.62, 2.9), (.90, -.35, 1.5), (.72, .25, .85), (.45, .60, .85), (.42, .70, .85)], 9, (0, 0, .054), .024, 'black'); p.done()
c = at(.30, .10, .20); p = P('cpu_power_cable', 'power', ex=(-.55, 0, .30)).box(c, (.13, .19, .11), 'black', .01)
ribbon(p, [c+V((-.05, 0, .0)), c+V((-.10, 0, .12)), c+V((.15, 0, .23)), (.90, 1.80, 4.35), (.92, 1.6, 3.0), (.92, .9, 1.5), (.75, .35, .95), (.62, .60, .95), (.62, .70, .95)], 4, (0, .045, 0), .022, 'yellow'); p.done()
p = P('gpu_power_cable', 'power', ex=(-2.9, -.55, .0)).box((-.62, .02, gz-.07), (.12, .37, .12), 'black', .01)
ribbon(p, [(-.67, .02, gz-.07), (-.80, .0, gz-.10), (-.86, -.25, gz-.45), (-.70, -.45, 1.7), (-.45, -.35, 1.2), (-.30, .1, .85), (-.30, .60, .80), (-.30, .70, .80)], 6, (0, .05, 0), .022, 'black'); p.done()
p = P('sata_power_cable', 'power', ex=(-1.25, .45, 0)).box((HX+.16, HY+.79, HZ-.05), (.26, .09, .07), 'black', .01).box((HX-.02, HY+.70, .795), (.26, .08, .07), 'black', .01)
ribbon(p, [(HX+.16, HY+.83, HZ-.05), (HX+.16, .0, HZ), (HX+.10, .10, .55), (HX+.0, .02, .74), (HX-.02, HY+.74, .795)], 4, (.04, 0, 0), .017, 'orange'); ribbon(p, [(HX+.12, .08, .52), (.10, .35, .55), (.10, .70, .55)], 4, (.04, 0, 0), .017, 'orange'); p.done()
p = P('sata_data_cable', 'power', ex=(-1.35, -.10, .25)).box(V(at(2.33, 2.02, .05))+V((0, -.16, 0)), (.07, .14, .10), 'red', .01).box((HX-.23, HY+.79, HZ-.05), (.16, .10, .06), 'red', .01)
q = V(at(2.33, 2.02, .05)); p.tube([q+V((0, -.2, 0)), q+V((-.05, -.42, -.1)), (.30, -.72, 1.75), (.0, -.50, 1.25), (HX-.20, -.02, .8), (HX-.23, .0, .45), (HX-.23, HY+.83, HZ-.05)], .032, 'red', 8, 8).done()
p = P('front_panel_cables', 'power', ex=(-.60, -.55, -.10)); q = V(at(2.15, 2.95, .07))
for i, m in enumerate(('red', 'white', 'blue', 'green')):
    p.box(q+V((-.02, .05-i*.032, 0)), (.07, .028, .055), 'black', .004); p.tube([q+V((-.05, .05-i*.032, 0)), q+V((-.16, .02-i*.035, -.05)), (.55, -.75-i*.02, 1.32+i*.03), (.66, -1.45, 1.6+i*.03), (.66, -1.78, 3.0), (.50+i*.03, -1.80, 4.4), (.30+i*.04, -1.75, 4.62)], .011, m, 6, 7)
p.done()

# ================= CASE =================
W, D0, H0, H1 = 1.10, 2.22, .12, 4.78
p = P('case_frame', 'case', ex=(.55, 0, 0)).box((0, 0, H0+.02), (2*W, 2*D0, .03), 'case', .008).box((0, 0, H1-.02), (2*W, 2*D0, .02), 'case', .008) if False else P('case_frame', 'case', ex=(.55, 0, 0))
p.box((0, -.72, H0+.02), (2*W, 2.98, .03), 'case', .008)                                                    # floor, open under the power supply fan
for x in (-.93, .93): p.box((x, 1.48, H0+.02), (.32, 1.46, .03), 'case', .006)
for x in (-W+.04, W-.04):
    for y in (-D0+.05, D0-.05): p.box((x, y, 2.45), (.07, .07, 4.62), 'case', .012)
    p.box((x, 0, H1-.05), (.06, 2*D0-.1, .06), 'case', .012)
for y in (-D0+.05, D0-.05): p.box((0, y, H1-.05), (2*W-.1, .06, .06), 'case', .012)
p.box((.80, .30, 2.85), (.02, 3.70, 3.55), 'case', .004)                                                   # tray the motherboard sits on
yr = D0-.02
frame(p, (-.36, yr, 3.55), Y, .66, .62, .57, .02, 'case', rnd=.0)
p.box((-1.02, yr, 3.55), (.08, .02, 1.32), 'case', .002).box((.86, yr, 3.55), (.24, .02, 1.72), 'case', .002).box((0, yr, 4.50), (2.1, .02, .30), 'case', .002).box((-.50, yr, 2.83), (1.12, .02, .12), 'case', .002)
p.box((.88, yr, 1.95), (.28, .02, 1.66), 'case', .002).box((-.90, yr, 1.95), (.28, .02, 1.66), 'case', .002).box((0, yr, 1.17), (1.5, .02, .12), 'case', .002)
for x in (-.93, .93): p.box((x, yr, .63), (.30, .02, .96), 'case', .002)
p.done()
P('glass_panel', 'case', ex=(-4.3, 0, 0)).box((-W-.01, 0, 2.45), (.035, 2*D0-.04, 4.58), 'glass', .010).done()
p = P('side_panel', 'case', ex=(1.5, 0, 0)).box((W+.01, 0, 2.45), (.025, 2*D0-.04, 4.58), 'case', .008).box((W+.026, 0, 2.45), (.012, 3.7, 3.9), 'case', .006); p.done()
p = P('front_panel', 'case', ex=(0, -1.75, 0)).box((0, -D0-.07, 2.45), (2*W, .03, 4.62), 'mesh', .012)
for i in range(40): p.box((0, -D0-.092, .62+i*.095), (1.84, .02, .045), 'case', .004)
for s in (-1, 1): p.box((s*1.03, -D0-.07, 2.45), (.10, .12, 4.62), 'case', .02)
for z in (.20, 4.70): p.box((0, -D0-.07, z), (2.1, .12, .12), 'case', .02)
p.done()
p = P('dust_filter', 'case', ex=(0, 0, .75))
for x in (-.94, .94): p.box((x, .15, H1+.012), (.06, 3.6, .03), 'plastic', .006)
for y in (-1.62, 1.92): p.box((0, y, H1+.012), (1.94, .06, .03), 'plastic', .006)
for i in range(58): p.box((0, -1.57+i*.0605, H1+.012), (1.86, .012, .008), 'mesh', 0)
for i in range(31): p.box((-.90+i*.06, .15, H1+.012), (.012, 3.5, .008), 'mesh', 0)
p.done()
P('psu_shroud', 'case', ex=(-1.35, 0, .0)).box((-.10, .22, 1.17), (1.86, 3.92, .025), 'case', .008).box((-1.03, .22, .66), (.02, 3.92, 1.02), 'case', .006).done()
p = P('standoffs', 'case', ex=(.28, 0, 0))
for u, v in ((.1, .1), (1.6, .1), (2.35, .1), (.1, 1.62), (1.6, 1.62), (2.35, 1.62), (.1, 2.95), (1.6, 2.95), (2.35, 2.95)): p.lathe(at(u, v, -.022), X, [(.022, -.0), (.036, .002), (.036, .058), (.02, .068)], 'gold', 6)
p.done()
p = P('slot_covers', 'case', ex=(0, .62, 0))
for z in (2.03, 1.83, 1.63, 1.43): p.box((.03, D0-.02, z), (1.42, .016, .155), 'steel', .004); [p.box((-.55+i*.16, D0-.01, z), (.10, .004, .03), 'black', 0) for i in range(8)]
p.done()
p = P('thumbscrews', 'case', ex=(0, 1.0, 0))
for z in (4.55, .35):
    for x in (-1.0, 1.0): p.lathe((x, D0-.05, z), Y, [(.025, 0), (.025, .05), (.065, .052), (.065, .13), (.055, .14)], 'steel', teeth=16, depth=.006)
p.done()
P('power_button', 'case', ex=(0, -.30, .95)).cyl((.62, -1.93, H1-.04), (.62, -1.93, H1+.012), .12, 'case', 32).lathe((.62, -1.93, H1+.0), Z, [(.09, 0), (.09, .035), (.08, .042)], 'steel', 32)._faces([[V((.62+q*math.cos(a), -1.93+q*math.sin(a), H1+h)) for q, h in ((.035, .040), (.045, .040), (.045, .046), (.035, .046))] for a in [2*math.pi*k/30 for k in range(30)]], 'white', close=True).box((.62, -1.89, H1+.044), (.012, .05, .006), 'white', 0).done()
p = P('front_usb_ports', 'case', ex=(0, -.30, .95))
for x in (.30, .02): p.box((x, -1.93, H1-.05), (.16, .08, .14), 'steel', .006).box((x, -1.93, H1+.021), (.13, .055, .004), 'black', 0).box((x, -1.918, H1+.024), (.10, .015, .004), 'blue', 0)
p.box((-.22, -1.93, H1-.05), (.11, .05, .14), 'steel', .02).box((-.22, -1.93, H1+.021), (.08, .025, .004), 'black', 0).cyl((-.42, -1.93, H1-.06), (-.42, -1.93, H1+.022), .04, 'dark', 18).cyl((-.42, -1.93, H1+.022), (-.42, -1.93, H1+.025), .02, 'black', 14).done()
p = P('case_feet', 'case', ex=(0, 0, -.45))
for x in (-.85, .85):
    for y in (-1.8, 1.8): p.lathe((x, y, .11), (0, 0, -1), [(.15, 0), (.15, .05), (.13, .07)], 'plastic', 28).cyl((x, y, .045), (x, y, .0), .11, 'rubber', 28)
p.done()

save('pc')
