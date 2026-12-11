"""Builds the Scene 07-C end card as self-contained HTML for 16:9, 9:16 and 1:1.
Rendered to PNG with render_endcard.mjs (Chromium shapes Urdu Nastaliq correctly; Blender 4.0 cannot).
All text and contact data live here: edit once, re-render every format."""
import base64, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[3]
A = ROOT / "assets"
OUT = pathlib.Path(__file__).resolve().parent

def b64(p): return base64.b64encode(p.read_bytes()).decode()

def svg(name, cls="ic"):
    s = (A / "icons" / name).read_text()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S).strip()
    s = re.sub(r'\s(width|height)="[^"]*"', "", s, count=2)
    s = re.sub(r'\sclass="[^"]*"', "", s, count=1)
    if name.startswith("si_"):  # simple-icons: filled glyphs
        s = s.replace("<svg", '<svg fill="currentColor"', 1)
    return s.replace("<svg", f'<svg class="{cls}"', 1)

# LinkedIn is not in the open icon sets (removed at LinkedIn's request): neutral "in" mark drawn here.
LINKEDIN = ('<svg class="soc-g" viewBox="0 0 24 24"><rect x="2" y="2" width="20" height="20" rx="4" '
            'fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="7.6" cy="7.4" r="1.4" fill="currentColor"/>'
            '<rect x="6.4" y="10" width="2.4" height="7.6" fill="currentColor"/><path d="M11 10h2.3v1.1c.5-.8 1.4-1.3 2.6-1.3 '
            '2 0 3 1.2 3 3.5v4.3h-2.4v-3.9c0-1.1-.4-1.7-1.3-1.7-1 0-1.7.7-1.7 1.9v3.7H11z" fill="currentColor"/></svg>')

DATA = dict(
    eyebrow="Call / WhatsApp Now For Free Consultation",
    eyebrow_ur="مفت مشاورت کے لیے ابھی کال یا واٹس ایپ کیجیے",
    phone="0300 0091881",
    email="info@orakser.com",
    address_1="33/C2, Sunset Commercial Street-1,",
    address_2="DHA Phase-2, Karachi, Pakistan",
    web="orakser.com",
    descriptor="DRAP Regulatory &amp; Intellectual Property Consultancy",
    tagline="Professional Guidance. Regulatory Assistance.",
    tagline_ur="پیشہ ورانہ رہنمائی۔ ریگولیٹری معاونت۔",
    legal="Orakser is an independent consultancy and is not affiliated with DRAP. Regulatory decisions rest with the competent authority.",
)

FORMATS = {  # name: (w, h, layout)
    "16x9": (1920, 1080, "row"),
    "9x16": (1080, 1920, "col"),
    "1x1": (1080, 1080, "square"),
}

CSS = """
@font-face{font-family:'Inter Tight';src:url(data:font/ttf;base64,%(inter)s) format('truetype');font-weight:100 900}
@font-face{font-family:'Nastaliq';src:url(data:font/ttf;base64,%(nast)s) format('truetype');font-weight:400 700}
:root{--navy:#081629;--navy2:#0E2643;--cyan:#25A9E0;--white:#F4F7FA;--silver:#9FB0C2;--ivory:#F5F2EC}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(w)dpx;height:%(h)dpx;overflow:hidden;background:var(--navy)}
body{font-family:'Inter Tight',sans-serif;color:var(--white);-webkit-font-smoothing:antialiased;
 background:radial-gradient(120%% 90%% at 30%% 40%%,#11294A 0%%,#0A1B33 45%%,#050D18 100%%);position:relative}
.grain{position:absolute;inset:0;opacity:.05;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence baseFrequency='.9' numOctaves='2'/></filter><rect width='100%%' height='100%%' filter='url(%%23n)'/></svg>")}
.line{position:absolute;height:2px;background:linear-gradient(90deg,transparent,var(--cyan) 18%%,var(--cyan) 82%%,transparent);
 box-shadow:0 0 12px rgba(37,169,224,.55);opacity:.9}
.ur{font-family:'Nastaliq',serif;direction:rtl;line-height:2.1}
.panel{background:var(--ivory);border-radius:18px;display:flex;align-items:center;justify-content:center;
 box-shadow:0 30px 80px rgba(0,0,0,.45), inset 0 0 0 1px rgba(255,255,255,.6)}
.panel img{width:82%%}
.desc{letter-spacing:.16em;text-transform:uppercase;font-weight:500;color:var(--silver)}
.eyebrow{letter-spacing:.14em;text-transform:uppercase;font-weight:600;color:var(--cyan)}
.phone{font-weight:600;letter-spacing:.01em;display:flex;align-items:center;gap:.35em}
.phone .ic{width:.62em;height:.62em;stroke-width:1.6;color:var(--cyan)}
.phone .wa{width:.6em;height:.6em;color:var(--cyan)}
.rule{height:1px;background:linear-gradient(90deg,rgba(159,176,194,.45),rgba(159,176,194,0))}
.row{display:flex;align-items:flex-start;gap:.8em;color:var(--white);font-weight:400}
.row .ic{flex:none;width:1.15em;height:1.15em;color:var(--cyan);stroke-width:1.6;margin-top:.12em}
.soc{display:flex;gap:.7em}
.soc span{width:2.3em;height:2.3em;border:1px solid rgba(159,176,194,.45);border-radius:50%%;display:flex;align-items:center;justify-content:center}
.soc svg{width:1.05em;height:1.05em;color:var(--white)}
.tag{font-weight:300;letter-spacing:.02em}
.legal{color:rgba(159,176,194,.75);font-weight:400;letter-spacing:.01em}
"""

def contact_block(fs):
    return f"""
<div class="eyebrow" style="font-size:{fs*0.62}px">{DATA['eyebrow']}</div>
<div class="ur" style="font-size:{fs*0.78}px;color:var(--silver);margin-top:{fs*0.45}px;text-align:left">{DATA['eyebrow_ur']}</div>
<div class="phone" style="font-size:{fs*2.6}px;margin:{fs*0.1}px 0 {fs*0.5}px">{svg('lu_phone.svg')}{svg('si_whatsapp.svg','wa')}<span>{DATA['phone']}</span></div>
<div class="rule" style="margin-bottom:{fs*0.9}px"></div>
<div class="row" style="font-size:{fs}px;margin-bottom:{fs*0.7}px">{svg('lu_mail.svg')}<span>{DATA['email']}</span></div>
<div class="row" style="font-size:{fs}px;margin-bottom:{fs*0.7}px;line-height:1.35">{svg('lu_map-pin.svg')}<span>{DATA['address_1']}<br>{DATA['address_2']}</span></div>
<div class="row" style="font-size:{fs}px;margin-bottom:{fs*1.1}px">{svg('lu_globe.svg')}<span style="font-weight:600">{DATA['web']}</span></div>
<div class="soc" style="font-size:{fs}px">
 <span>{svg('si_instagram.svg','soc-g')}</span><span>{svg('si_facebook.svg','soc-g')}</span><span>{LINKEDIN}</span><span>{svg('si_x.svg','soc-g')}</span>
</div>"""

def logo_block(pw, ph, fs):
    return f"""
<div class="panel" style="width:{pw}px;height:{ph}px"><img src="data:image/png;base64,{LOGO}"></div>
<div class="desc" style="font-size:{fs*0.62}px;margin-top:{fs*1.1}px">{DATA['descriptor']}</div>"""

def tag_block(fs, align="left"):
    return f"""
<div style="text-align:{align}">
 <div class="tag" style="font-size:{fs*1.05}px">{DATA['tagline']}</div>
 <div class="ur" style="font-size:{fs*0.95}px;color:var(--silver);text-align:{align}">{DATA['tagline_ur']}</div>
</div>"""

def page(w, h, layout):
    css = CSS % dict(inter=INTER, nast=NAST, w=w, h=h)
    if layout == "row":
        fs = 30
        body = f"""
<div class="line" style="left:0;right:0;top:{h*0.5}px;opacity:.0"></div>
<div style="position:absolute;left:150px;top:235px">{logo_block(700, 400, fs)}
 <div style="margin-top:70px">{tag_block(fs)}</div></div>
<div style="position:absolute;left:1000px;top:235px;width:780px">{contact_block(fs)}</div>
<div class="line" style="left:150px;width:1620px;top:175px;opacity:.35;height:1px"></div>
<div class="legal" style="position:absolute;left:150px;bottom:56px;font-size:17px">{DATA['legal']}</div>"""
    elif layout == "col":
        fs = 34
        body = f"""
<div style="position:absolute;left:90px;right:90px;top:170px">{logo_block(900, 500, fs)}</div>
<div class="line" style="left:90px;right:90px;top:870px;opacity:.35;height:1px"></div>
<div style="position:absolute;left:90px;right:90px;top:930px">{contact_block(fs)}</div>
<div style="position:absolute;left:90px;right:90px;bottom:200px">{tag_block(fs)}</div>
<div class="legal" style="position:absolute;left:90px;right:90px;bottom:80px;font-size:19px;line-height:1.4">{DATA['legal']}</div>"""
    else:  # square
        fs = 25
        body = f"""
<div style="position:absolute;left:80px;top:80px"><div class="panel" style="width:430px;height:245px"><img src="data:image/png;base64,{LOGO}"></div></div>
<div style="position:absolute;left:560px;top:96px;width:440px">
 <div class="desc" style="font-size:{fs*0.62}px;line-height:1.7">{DATA['descriptor']}</div>
 <div style="margin-top:{fs*1.0}px">{tag_block(fs*0.92)}</div></div>
<div class="line" style="left:80px;right:80px;top:385px;opacity:.35;height:1px"></div>
<div style="position:absolute;left:80px;right:80px;top:425px">{contact_block(fs)}</div>
<div class="legal" style="position:absolute;left:80px;right:80px;bottom:46px;font-size:14px;line-height:1.4">{DATA['legal']}</div>"""
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body><div class='grain'></div>{body}</body></html>"

LOGO = b64(A / "logo/orakser_logo_cropped.png")
INTER = b64(A / "fonts/InterTight.ttf")
NAST = b64(A / "fonts/NotoNastaliqUrdu.ttf")

if __name__ == "__main__":
    for name, (w, h, layout) in FORMATS.items():
        (OUT / f"endcard_{name}.html").write_text(page(w, h, layout), encoding="utf-8")
        print("wrote", f"endcard_{name}.html", w, h)
