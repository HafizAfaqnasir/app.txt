"""SCRATCH (guide) Urdu VO for timing only. Model: facebook/mms-tts-urd-script_arabic (CC-BY-NC 4.0):
NOT for the delivered commercial film. Replace with the professional voice recording."""
import json, os, subprocess, numpy as np, soundfile as sf, torch
from scipy.signal import resample_poly
from transformers import VitsModel, AutoTokenizer
HERE = os.path.dirname(os.path.abspath(__file__))
LINES = [
 (2.0, "ہر دوا، ہر طبّی پروڈکٹ کا ایک سفر ہوتا ہے۔"),
 (6.4, "اور ہر سفر کے لیے، درست ریگولیٹری راستہ جاننا ضروری ہے۔"),
 (10.6, "ڈرگ ریگولیٹری اتھارٹی آف پاکستان، ڈریپ،"),
 (14.2, "ادویات، بائیولوجیکل پروڈکٹس، میڈیکل ڈیوائسز اور دیگر ریگولیٹڈ ہیلتھ کیئر مصنوعات کو ریگولیٹ کرتی ہے،"),
 (18.8, "تاکہ معیار، حفاظت اور افادیت یقینی رہے۔"),
 (22.4, "چاہے آپ ادویات تیار کرتے ہوں، درآمد کرتے ہوں یا تقسیم،"),
 (25.8, "میڈیکل ڈیوائسز ہوں، بائیولوجیکل پروڈکٹس، یا متبادل ادویات اور ہیلتھ پروڈکٹس،"),
 (33.6, "ہر زمرے کے اپنے تقاضے ہیں۔ اور انہیں سمجھنا، پہلا قدم ہے۔"),
 (40.0, "پروڈکٹ رجسٹریشن ہو یا اینلسٹمنٹ،"),
 (44.5, "مینوفیکچرنگ یا امپورٹ کا اسٹیبلشمنٹ لائسنس،"),
 (50.0, "رینیول، ویری ایشن، یا ریگولیٹری دستاویزات،"),
 (56.0, "ہر درخواست ایک الگ راستہ ہے۔"),
 (59.0, "اور ہر راستہ، اپنی جگہ پوری توجہ مانگتا ہے۔"),
 (62.6, "میڈیکل ڈیوائسز کے تقاضے ان کی رسک کلاس پر منحصر ہیں،"),
 (66.6, "اور اس پر کہ ڈیوائس یہاں تیار ہوتی ہے، یا درآمد کی جاتی ہے۔"),
 (71.0, "اسٹیبلشمنٹ لائسنس کے ساتھ ساتھ، پروڈکٹ کی اینلسٹمنٹ یا رجسٹریشن بھی دیکھنی ہوتی ہے۔"),
 (78.4, "اوراکسر میں، ہم پہلے آپ کے کاروبار اور پروڈکٹ کو سمجھتے ہیں،"),
 (82.4, "متعلقہ دستاویزات کی تیاری میں مدد کرتے ہیں،"),
 (86.6, "درخواست کے عمل میں رہنمائی کرتے ہیں،"),
 (90.8, "اور طے شدہ دائرہ کار میں، فالو اپ تک آپ کے ساتھ رہتے ہیں۔"),
 (96.2, "اور آپ کی پروڈکٹ کے نام، ڈیزائن اور ایجاد کے تحفظ کے لیے، ٹریڈ مارک، ڈیزائن اور پیٹنٹ، انٹلیکچوئل پراپرٹی خدمات بھی۔"),
 (102.0, "پاکستان میں کسی ریگولیٹڈ ہیلتھ کیئر پروڈکٹ کو تیار، درآمد یا لانچ کرنے کا ارادہ ہے؟"),
 (107.8, "پیشہ ورانہ ریگولیٹری مشاورت کے لیے، اوراکسر سے رابطہ کیجیے۔"),
 (113.0, "ریگولیٹری سفر، آئیے، مل کر طے کریں۔"),
]
tok = AutoTokenizer.from_pretrained("facebook/mms-tts-urd-script_arabic")
model = VitsModel.from_pretrained("facebook/mms-tts-urd-script_arabic"); model.eval()
model.speaking_rate = 1.18; model.noise_scale = 0.5
torch.manual_seed(1)
SR = 48000; total = np.zeros(int(122 * SR), dtype=np.float32); t_end = 0; timeline = []
for i, (t, txt) in enumerate(LINES):
    with torch.no_grad():
        wav = model(**tok(txt, return_tensors="pt")).waveform[0].numpy()
    wav = resample_poly(wav, 3, 1).astype(np.float32)  # 16k -> 48k
    raw = os.path.join(HERE, "voiceover", "scratch_lines", f"raw_{i:02d}.wav"); sf.write(raw, wav, SR)
    st = raw.replace("raw_", "tempo_")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "atempo=1.12", st], check=True)
    wav, _ = sf.read(st, dtype="float32"); os.remove(raw); os.remove(st)
    wav /= max(1e-6, np.abs(wav).max()); wav *= 0.7
    start = max(t, t_end + 0.25); dur = len(wav) / SR
    sf.write(os.path.join(HERE, "voiceover", "scratch_lines", f"line_{i:02d}.wav"), wav, SR)
    a = int(start * SR); total[a:a + len(wav)] += wav[:len(total) - a]
    t_end = start + dur; timeline.append(dict(i=i, planned=t, start=round(start, 2), end=round(t_end, 2), text=txt))
    print(f"{i:02d} {start:6.2f}-{t_end:6.2f} (planned {t})", flush=True)
sf.write(os.path.join(HERE, "voiceover", "voiceover_SCRATCH_mms_noncommercial.wav"), total, SR)
json.dump(timeline, open(os.path.join(HERE, "voiceover", "vo_timeline.json"), "w"), ensure_ascii=False, indent=1)
