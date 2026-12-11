"""Generates our own generic label/screen textures (no real brands) with Pillow."""
from PIL import Image, ImageDraw, ImageFont
import math, os
T = "assets/textures"; F = "assets/fonts/InterTight.ttf"
def font(sz, w=600):
    f = ImageFont.truetype(F, sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
CY=(37,169,224); NV=(10,26,47); GR=(110,120,132)

def label(name, w, h, title, sub, foot, band=CY, bg=(246,247,248), title_col=NV, leaf=False):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    # wraps around a cylinder: content sits in the centre 45% (facing camera)
    cx = w // 2
    d.rectangle([0, int(h*0.80), w, int(h*0.86)], fill=band)
    d.rectangle([0, int(h*0.12), w, int(h*0.135)], fill=band)
    f1 = font(int(h*0.17), 700); f2 = font(int(h*0.075), 500); f3 = font(int(h*0.055), 400)
    d.text((cx, int(h*0.36)), title, font=f1, fill=title_col, anchor="mm")
    d.text((cx, int(h*0.56)), sub, font=f2, fill=GR, anchor="mm")
    d.text((cx, int(h*0.70)), foot, font=f3, fill=GR, anchor="mm")
    if leaf:
        for i in range(5):
            a = -0.9 + i*0.45; x0 = cx + int(h*0.36*math.cos(a+1.57)); 
        d.arc([cx-int(h*0.5), int(h*0.18), cx+int(h*0.5), int(h*0.9)], 200, 340, fill=(90,130,70), width=3)
    im.save(os.path.join(T, name)); print("wrote", name)

label("label_bottle.png", 2048, 640, "YOUR BRAND", "Paracetamol Tablets BP 500 mg", "60 tablets  ·  For oral use")
label("label_vial.png", 1024, 400, "BIOLOGIC", "10 ml single-dose vial", "Store at 2–8 °C", band=(37,169,224))
label("label_dropper.png", 1536, 600, "HERBAL EXTRACT", "30 ml oral drops", "Natural formulation", band=(110,150,80))
label("carton_front.png", 1024, 1400, "", "", "", band=(110,150,80), bg=(236,230,218))
# carton: kraft + white panel design
im = Image.open(os.path.join(T,"carton_front.png")); d = ImageDraw.Draw(im)
d.rectangle([0,0,1024,1400], fill=(196,164,120)); d.rectangle([90,180,934,1220], fill=(244,241,234))
d.text((512,520),"HERBAL", font=font(130,700), fill=NV, anchor="mm"); d.text((512,660),"DROPS", font=font(130,700), fill=NV, anchor="mm")
d.text((512,820),"30 ml  ·  Oral drops", font=font(48,500), fill=GR, anchor="mm")
d.rectangle([90,1100,934,1130], fill=(110,150,80)); im.save(os.path.join(T,"carton_front.png"))
# monitor screen: abstract waveform, no readings
im = Image.new("RGB",(1200,700),(4,8,14)); d = ImageDraw.Draw(im)
for row,amp,col in ((180,60,CY),(380,30,(90,200,150)),(560,22,(200,200,210))):
    pts=[]
    for x in range(40,1160,4):
        t=(x%260)/260; y=row
        if 0.30<t<0.34: y-=amp*2.2
        elif 0.34<t<0.38: y+=amp*0.9
        else: y-=amp*0.15*math.sin(x/18)
        pts.append((x,y))
    d.line(pts, fill=col, width=4)
im.save(os.path.join(T,"screen_wave.png")); print("wrote screen_wave.png")
