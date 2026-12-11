# DESIGN.md: Orakser trademark landing page

## Brief
- Subject: Orakser (Orakzai Services), IP and business law firm in Pakistan, active since 2010.
- Audience: Pakistani founders, restaurant owners and corporate directors who need a trademark.
- Job: get a free clearance check request (form, chatbot, call or WhatsApp to 0300-0091881).
- Constraint: static HTML/CSS/JS, no build step, deployed on Vercel (root `landing-page-trademark`).

## Concept card
```
Idea:        Your brand name, entered on the register.
Metaphor:    The Trade Marks Register: ruled entries, a class number, an applicant, a seal.
Signature:   Live register entry in the hero. What the visitor types in the slim form is set
             in large serif on a register card, and a red ® seal stamps on it.
Emotion:     Calm authority: this firm files, it does not sell.
Motion verb: Stamp like a seal, settle like paper.
Screenshot:  The visitor's own brand name on the register card with the red seal.
```

## System
- Palette: ground #F6F6F3 (paper), ink #0D1014, muted #59606A, line #DCDDD8,
  seal red #D50F22 (from the logo red, darkened for AA), registry navy #0C1724 (dark bands),
  sky #48BEF1 (logo blue, only on navy).
- Type: Fraunces (display, opsz, italic for the accent word) + Inter Tight (UI and body).
- Grid: 12 columns, max 1240px, side padding clamp(20px, 5vw, 64px). The old page had no side
  padding, so content touched the screen edge; every section now sits in `.wrap`.
- Shape: 2px radius on inputs and cards, full pill only on the chat launcher.
- Motion: one ease `cubic-bezier(.2,.7,.1,1)`. Reveals settle 14px upward. The seal stamps
  (scale 1.4 to 1, rotate -12deg to 0). The circular seal text turns slowly at rest (idle state).
  All of it is off under `prefers-reduced-motion`.

## Conversion decisions
- Hero form cut from 2 steps and 9 inputs to 3 fields (brand, name, phone), max width 380px.
- No auto-opening popup. Every CTA scrolls to the nearest form and focuses the first field.
- Chat is a guided chatbot: brand, category, name, WhatsApp number (validated), then a
  pre-filled WhatsApp hand-off. The launcher shows no phone number.
