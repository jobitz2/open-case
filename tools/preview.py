"""Contact renders. args: <repo> <outdir> <mode: gate|parts>"""
import bpy,sys,math
from mathutils import Vector as V
R,OUT,MODE=sys.argv[-3:]; NAME="pc"
if ":" in MODE: MODE,NAME=MODE.split(":")
bpy.ops.wm.open_mainfile(filepath=f"{R}/model/build/{NAME}.blend")
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_object_outline=False
sc.render.film_transparent=False; w=bpy.data.worlds.new('w'); sc.world=w; sh.background_type='VIEWPORT'; sh.background_color=(.75,.77,.78)
sc.view_settings.view_transform='Standard'
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_start=.01
def shot(n,pos,t,lens=50,res=(1200,760)):
    cam.lens=lens; sc.render.resolution_x,sc.render.resolution_y=res; co.location=pos; co.rotation_euler=(V(t)-V(pos)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f"{OUT}/{n}.png"; bpy.ops.render.render(write_still=True)
parts=[o for o in bpy.data.objects if 'id' in o]
if NAME=='laptop' and MODE=='gate':
    shot('g1',(-6,-10,7),(0,.6,1.2),50); [setattr(o,'hide_render',True) for o in parts if 'cover' in o]
    shot('g2',(-2.5,-6.5,8),(0,.3,.3),50); shot('g3',(-3,-3.5,3.5),(0,.5,.1),45)
    for o in parts: o.location=(o['ex'][0],-o['ex'][2],o['ex'][1]); o.hide_render=False
    shot('g4',(-7,-12,7),(0,.3,2),45)
elif MODE=='gate':
    shot('g1',(-9,-9,6),(0,0,2.4),50); [setattr(o,'hide_render',True) for o in parts if 'cover' in o]
    shot('g2',(-9.5,-6,4.6),(0,0,2.4),50); shot('g3',(-5,-1.5,3.6),(.2,.6,2.9),40); shot('g4',(-5,8,4.5),(0,.6,2.4),45)
    for o in parts: o.location=(o['ex'][0],-o['ex'][2],o['ex'][1]); o.hide_render=o['id'] in ('glass_panel',)
    shot('g5',(-13,-12,7),(-.8,0,2.3),45)
else:
    n=0
    for k in sorted({o['id'] for o in parts}):
        sel=[o for o in parts if o['id']==k]
        if k=='case_fans': sel=sel[:1]
        for o in parts: o.hide_render=o not in sel
        q=[o.matrix_world@V(c) for o in sel for c in o.bound_box]; lo=V([min(v[i] for v in q) for i in range(3)]); hi=V([max(v[i] for v in q) for i in range(3)]); c=(lo+hi)/2; r=(hi-lo).length/2
        d=V((-.8,.6,.35)) if sel[0]['system']=='ports' or k in('power_inlet','power_switch','slot_covers','thumbscrews') else V((-.75,-.5,-.6)) if k in ('gpu_fans','graphics_card','gpu_chip','vram','gpu_heatsink','psu_fan') else V((-.8,-.5,.4))
        shot('p_'+k,c+d.normalized()*r*4.0,c,60,(300,240))
