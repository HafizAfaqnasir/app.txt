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
             in large serif on a register card, and a sky-blue ® seal stamps on it.
Emotion:     Calm authority: this firm files, it does not sell.
Motion verb: Stamp like a seal, settle like paper.
Screenshot:  The visitor's own brand name on the register card with the sky-blue seal.
```

## System
- Palette (matches the live site orakser-website.vercel.app): navy-deep #071226, navy #0B1A33,
  navy-2 #10264A, brand red #E11D2E (buttons, icon tiles, trust numbers), red text #D0142A,
  sky #38BDF8 (accents on navy, labels, timeline), ground #F5F8FC, tint #EEF3FA, ink #0F1B2D,
  muted #56637A, line #E1E7F0. Section labels: red dash + sky/blue uppercase tracked text.
  In styles.css the legacy token names --gold / --gold-light now hold red / sky.
- Type: Playfair Display (display, italic for the accent words) + DM Sans (UI and body).
- Hero: dark navy like the Orakser website, with sky grid lines and a white form card.
- Page order: Hero, Trust strip (white bar overlapping the hero, red numbers, cities),
  Risk (2-3 lines), Trademark services (6 cards), Process (5 steps with time estimates,
  line draws on scroll), Why Orakser (sticky left column with 01/04 counter + progress bar,
  cards activate as they reach mid-screen, like the main site), Proof (3 YouTube shorts as
  click-to-load facades, text reviews, client logo marquee), FAQ, Closer form, Footer.
- Grid: 12 columns, max 1240px, side padding clamp(20px, 5vw, 64px). The old page had no side
  padding, so content touched the screen edge; every section now sits in `.wrap`.
- Shape: 14 to 16px radius on cards, 8px on red buttons, 2px on inputs, pill on chips and the chat launcher.
- Motion: one ease `cubic-bezier(.2,.7,.1,1)`. Reveals settle 14px upward. The seal stamps
  (scale 1.4 to 1, rotate -12deg to 0). The circular seal text turns slowly at rest (idle state).
  All of it is off under `prefers-reduced-motion`.

## Conversion decisions
- Hero form cut from 2 steps and 9 inputs to 3 fields (brand, name, phone), max width 380px.
- No auto-opening popup. Every CTA scrolls to the nearest form and focuses the first field.
- Chat is a guided chatbot: brand, category, name, WhatsApp number (validated), then a
  pre-filled WhatsApp hand-off. The launcher shows no phone number.
