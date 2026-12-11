# Quality Checklist

Run at each gate: **Style frames → Animatic → Preview renders → Final**. Mark ✅ / ❌ / n/a with a note.

## Regulatory and legal accuracy (blocking at every gate)
- [ ] Only client-confirmed services appear (Scene 04 lanes match the confirmed list)
- [ ] Registration, enlistment and establishment licensing are visibly separate (separate lines, never merged)
- [ ] Medical device class → process mapping matches the confirmed regulatory review
- [ ] No DRAP logo, government emblem, stamp, certificate, approval mark or portal UI
- [ ] No "approved", "guaranteed", "fast" or time-bound promises, in VO or on screen
- [ ] No implied DRAP affiliation; end-card legal line present and approved
- [ ] No real brand names on product labels; no fake readings on device screens
- [ ] No testimonials, client logos or achievements

## Brand
- [ ] Logo is the supplied artwork, unmodified, correct colours (#EC1C24 / #25A9E0 / #231F20)
- [ ] Logo legible on its background (descriptor visible)
- [ ] Contact details exactly as supplied by the client
- [ ] Palette: navy / white / cyan / silver; red only for the logo moment

## Picture
- [ ] One clear subject per shot; the eye lands on product or line first
- [ ] No camera clipping through geometry; no popping objects
- [ ] Easing: no linear starts/stops, no overshoot or bounce
- [ ] Light direction and shadow direction consistent with the lighting bible
- [ ] Glass/transmission free of fireflies and noise; no z-fighting
- [ ] Line continuity: exits and entries match across cuts
- [ ] Motion blur present and consistent (180°)
- [ ] Safe areas: titles inside 90 % action-safe; 9:16 and 1:1 re-framed, not cropped off

## Typography
- [ ] Urdu Nastaliq renders correctly (joined letters, correct dots, no boxes); a native reader has checked it
- [ ] Each card readable: hold ≥ 0.5 s + 0.3 s per word
- [ ] Max 6 words per card; consistent fonts, sizes and tracking

## Sound
- [ ] VO intelligible and dominant; music ducked 8–10 dB under voice
- [ ] Integrated loudness −14 LUFS (web) ±1; true peak ≤ −1 dBTP
- [ ] SFX synced to picture within ±1 frame
- [ ] Music and SFX are original or licensed (licence on file); VO is commercially licensed (no CC-BY-NC scratch voice in the final)
- [ ] Sonic logo lands on the logo reveal

## Technical delivery
- [ ] Duration 100–120 s
- [ ] 16:9 master: resolution as agreed (native 1080p, or 4K GPU render, or upscale clearly labelled)
- [ ] 30 fps constant, H.264 High, yuv420p, AAC 48 kHz
- [ ] 1080×1920 and 1080×1080 versions exported and checked end to end
- [ ] Each file plays end to end (ffprobe + full decode test); frame count matches
- [ ] Project files, scripts, fonts and asset inventory archived
