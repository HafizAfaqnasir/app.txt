"""On-screen typography for the 16:9 film: every cue becomes a transparent 1920x1080 PNG
(Chromium shapes Nastaliq; Blender 4.0 cannot). Timings follow creative/storyboard.md and
the animation keys in blender/scripts. Writes overlays.html + cues.json; render with
render_overlays.mjs, composite with editing/project/assemble.py."""
import base64, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent
A = ROOT / "assets"
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()

# id, in, out, style, payload
CUES = []
def cue(i, t0, t1, style, **kw):
    CUES.append(dict(id=i, t0=round(t0, 2), t1=round(t1, 2), style=style, **kw))

cue("s01_brand", 7.0, 9.8, "brand", en="ORAKSER", sub="DRAP Regulatory Consultancy", ur="ڈریپ ریگولیٹری کنسلٹنسی")
cue("s02_drap", 14.5, 18.3, "eyebrow", en="Drug Regulatory Authority of Pakistan", ur="ڈرگ ریگولیٹری اتھارٹی آف پاکستان")
for k, (en, ur, t) in enumerate([("Quality", "معیار", 18.73), ("Safety", "حفاظت", 19.67), ("Efficacy", "افادیت", 20.6)]):
    cue(f"s02_triad{k}", t, 21.75, "triad", en=en, ur=ur, slot=k)
for i, (en, ur, t0, t1) in enumerate([
        ("Pharmaceuticals", "ادویات", 22.6, 25.2),
        ("Medical Devices", "میڈیکل ڈیوائسز", 25.8, 28.3),
        ("Biologicals", "بائیولوجیکل پروڈکٹس", 28.7, 30.9),
        ("Alternative Medicines &amp; Health Products", "متبادل ادویات و ہیلتھ پروڈکٹس", 31.2, 34.3),
        ("Other Regulated Products", "دیگر ریگولیٹڈ پروڈکٹس", 35.0, 37.6)]):
    cue(f"s03_cat{i}", t0, t1, "lt", en=en, ur=ur, idx=f"{i+1:02d} / 05")
cue("s04_title", 38.5, 41.8, "center", en="Regulatory Services", ur="ریگولیٹری خدمات")
LANES = [("Product Registration", "پروڈکٹ رجسٹریشن"),
         ("Product Enlistment", "پروڈکٹ اینلسٹمنٹ"),
         ("Medical Device Registration", "میڈیکل ڈیوائس رجسٹریشن"),
         ("Manufacturing Establishment Licence", "مینوفیکچرنگ لائسنس"),
         ("Import Establishment Licence", "امپورٹ لائسنس"),
         ("Renewals &amp; Variations", "رینیول و ویری ایشن"),
         ("Regulatory Documentation", "ریگولیٹری دستاویزات"),
         ("Consultancy &amp; Application Assistance", "مشاورت و معاونت")]
for i, (en, ur) in enumerate(LANES):
    t0 = 38 + (121 + 67.5 * i + 20) / 30
    cue(f"s04_lane{i}", t0, t0 + 2.05, "lt", en=en, ur=ur, idx=f"{i+1:02d} / 08")
cue("s05_classes", 62.5, 65.8, "lt", en="Medical Devices · Risk Classes A – D", ur="میڈیکل ڈیوائسز · رسک کلاس اے تا ڈی", idx="Medical Devices Rules, 2017")
cue("s05_local", 66.3, 70.3, "side", en="Local Manufacture", ur="مقامی تیاری", side="left")
cue("s05_import", 66.5, 70.3, "side", en="Import", ur="درآمد", side="right")
cue("s05_path", 71.0, 77.6, "path")
for i, (en, ur, t0, t1) in enumerate([
        ("Consultation", "مشاورت", 78.4, 81.8),
        ("Documentation", "دستاویزات", 82.2, 85.8),
        ("Application Assistance", "درخواست میں معاونت", 86.2, 90.3),
        ("Follow-up", "فالو اَپ", 90.7, 95.6)]):
    cue(f"s06_stage{i}", t0, t1, "stage", en=en, ur=ur, n=f"{i+1:02d}")
for k, (en, t) in enumerate([("Trademark", 96.25), ("Design", 97.75), ("Patent", 99.75)]):
    cue(f"s06b_w{k}", t, 100.9, "ipword", en=en, slot=k)
cue("s06b_title", 98.2, 100.9, "iptitle", en="Intellectual Property", ur="انٹلیکچوئل پراپرٹی")
cue("s07_logo", 110.3, 113.6, "logo", sub="DRAP Regulatory &amp; Intellectual Property Consultancy")
cue("review_tag", 0, 120, "tag", en="REVIEW CUT · preview render · scratch voice (not final)")

CSS = """
@font-face{font-family:'Inter Tight';src:url(data:font/ttf;base64,%(inter)s) format('truetype');font-weight:100 900}
@font-face{font-family:'Nastaliq';src:url(data:font/ttf;base64,%(nast)s) format('truetype');font-weight:400 700}
:root{--cyan:#25A9E0;--white:#F4F7FA;--silver:#B7C4D2}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;background:transparent;overflow:hidden}
body{font-family:'Inter Tight',sans-serif;color:var(--white);-webkit-font-smoothing:antialiased;position:relative}
.sh{text-shadow:0 2px 18px rgba(3,10,22,.55),0 0 2px rgba(3,10,22,.35)}
.ur{font-family:'Nastaliq',serif;direction:rtl;line-height:2.0;color:var(--silver)}
.caps{text-transform:uppercase;letter-spacing:.16em;font-weight:500}
.rule{height:2px;width:56px;background:var(--cyan);box-shadow:0 0 10px rgba(37,169,224,.7)}
.scrim{position:absolute;left:0;right:0;bottom:0;height:420px;background:linear-gradient(0deg,rgba(4,12,26,.55),rgba(4,12,26,0))}
"""

TPL = {
 "brand": lambda c: f"""<div class=scrim></div><div class=sh style="position:absolute;left:0;right:0;bottom:150px;text-align:center">
  <div style="font-size:64px;font-weight:600;letter-spacing:.32em;padding-left:.32em">{c['en']}</div>
  <div class=caps style="font-size:22px;color:var(--silver);margin-top:14px">{c['sub']}</div>
  <div class=ur style="font-size:30px;text-align:center;margin-top:2px">{c['ur']}</div></div>""",
 "eyebrow": lambda c: f"""<div class=sh style="position:absolute;left:150px;top:120px">
  <div class=rule></div><div class=caps style="font-size:24px;margin-top:20px">{c['en']}</div>
  <div class=ur style="font-size:28px;text-align:left">{c['ur']}</div></div>""",
 "triad": lambda c: f"""<div class=sh style="position:absolute;bottom:120px;left:{560 + c['slot']*400}px;width:400px;text-align:center">
  <div class=caps style="font-size:30px;font-weight:600;letter-spacing:.22em">{c['en']}</div>
  <div class=ur style="font-size:32px;text-align:center">{c['ur']}</div></div>"""
  + ("" if c['slot'] == 0 else f"""<div style="position:absolute;bottom:170px;left:{560 + c['slot']*400}px;width:1px;height:56px;background:rgba(183,196,210,.5)"></div>"""),
 "lt": lambda c: f"""<div class=scrim></div><div class=sh style="position:absolute;left:150px;bottom:110px">
  <div style="display:flex;align-items:center;gap:18px"><div class=rule></div><div class=caps style="font-size:17px;color:var(--cyan);letter-spacing:.2em">{c['idx']}</div></div>
  <div class=caps style="font-size:40px;font-weight:600;letter-spacing:.1em;margin-top:18px">{c['en']}</div>
  <div class=ur style="font-size:34px;text-align:left;margin-top:0">{c['ur']}</div></div>""",
 "center": lambda c: f"""<div class=sh style="position:absolute;left:0;right:0;top:150px;text-align:center">
  <div class=rule style="margin:0 auto 22px"></div>
  <div class=caps style="font-size:46px;font-weight:600;letter-spacing:.24em;padding-left:.24em">{c['en']}</div>
  <div class=ur style="font-size:36px;text-align:center">{c['ur']}</div></div>""",
 "side": lambda c: f"""<div class=sh style="position:absolute;bottom:150px;{'left:170px;text-align:left' if c['side']=='left' else 'right:170px;text-align:right'}">
  <div class=rule style="{'' if c['side']=='left' else 'margin-left:auto'}"></div>
  <div class=caps style="font-size:30px;font-weight:600;margin-top:18px">{c['en']}</div>
  <div class=ur style="font-size:30px;text-align:{'left' if c['side']=='left' else 'right'}">{c['ur']}</div></div>""",
 "path": lambda c: """<div class=scrim></div><div class=sh style="position:absolute;left:0;right:0;bottom:105px;display:flex;justify-content:center;align-items:flex-start;gap:46px">
  <div style="text-align:center"><div class=caps style="font-size:26px;font-weight:600">Establishment Licence</div><div class=ur style="font-size:28px;text-align:center">اسٹیبلشمنٹ لائسنس</div></div>
  <div style="font-size:30px;color:var(--cyan);margin-top:-2px">→</div>
  <div style="text-align:center"><div class=caps style="font-size:26px;font-weight:600">Enlistment <span style="color:var(--cyan)">(A)</span></div><div class=ur style="font-size:28px;text-align:center">اینلسٹمنٹ</div></div>
  <div style="font-size:30px;color:rgba(183,196,210,.6);margin-top:-2px">·</div>
  <div style="text-align:center"><div class=caps style="font-size:26px;font-weight:600">Registration <span style="color:var(--cyan)">(B · C · D)</span></div><div class=ur style="font-size:28px;text-align:center">رجسٹریشن</div></div></div>""",
 "stage": lambda c: f"""<div class=scrim></div><div class=sh style="position:absolute;left:150px;bottom:110px;display:flex;align-items:flex-end;gap:30px">
  <div style="font-size:120px;font-weight:200;line-height:.82;color:var(--cyan);letter-spacing:-.02em">{c['n']}</div>
  <div><div class=caps style="font-size:40px;font-weight:600;letter-spacing:.1em">{c['en']}</div>
  <div class=ur style="font-size:34px;text-align:left">{c['ur']}</div></div></div>""",
 "ipword": lambda c: f"""<div class=sh style="position:absolute;top:130px;left:{660 + c['slot']*200}px;width:200px;text-align:center">
  <div class=caps style="font-size:21px;font-weight:600;letter-spacing:.24em;color:var(--white)">{c['en']}</div></div>""",
 "iptitle": lambda c: f"""<div class=scrim></div><div class=sh style="position:absolute;left:0;right:0;bottom:110px;text-align:center">
  <div class=rule style="margin:0 auto 20px"></div>
  <div class=caps style="font-size:40px;font-weight:600;letter-spacing:.2em;padding-left:.2em">{c['en']}</div>
  <div class=ur style="font-size:34px;text-align:center">{c['ur']}</div></div>""",
 "logo": lambda c: f"""<div style="position:absolute;left:0;right:0;bottom:95px;text-align:center">
  <div style="display:inline-flex;align-items:center;justify-content:center;width:470px;height:220px;background:#F5F2EC;border-radius:16px;box-shadow:0 24px 70px rgba(0,0,0,.5)"><img src="data:image/png;base64,{LOGO}" style="width:390px"></div>
  <div class="caps sh" style="font-size:19px;color:var(--silver);margin-top:22px;letter-spacing:.2em">{c['sub']}</div></div>""",
 "tag": lambda c: f"""<div style="position:absolute;right:36px;top:30px;font-size:15px;letter-spacing:.12em;color:rgba(255,255,255,.55);background:rgba(0,0,0,.35);padding:7px 12px;border-radius:4px">{c['en']}</div>""",
}

LOGO = b64(A / "logo" / "orakser_logo_cropped.png")
css = CSS % dict(inter=b64(A / "fonts" / "InterTight.ttf"), nast=b64(A / "fonts" / "NotoNastaliqUrdu.ttf"))
for c in CUES:
    c["html"] = TPL[c["style"]](c)
(OUT / "overlays.html").write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{css}</style></head><body id=b></body></html>")
(OUT / "cues.json").write_text(json.dumps(CUES, ensure_ascii=False, indent=1))
print(len(CUES), "cues")
