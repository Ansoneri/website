# Ansoneri design system

Ansoneri is the coaching brand of Kristers Ansons, fitnesa un mentālās veiktspējas treneris: elite physical and mental preparation, drawn in the lab and tested on the field. The look is black, grainy and athletic, with one line of light running through it.

When references disagree about the look, follow this order: the business card for its layout, the website (home and Par mani), the digital plans and covers, then everything else. For words, follow VALODA.md: the card files on hand carry older text. Values here are frozen until 1 February 2027: use them, do not adjust them.

The feeling to check against: masculine, personal, serious, athletic, aesthetic, modern, urban, optimistic about the future.

## Start here

1. Ground in `ink` with grain, or `bone` for a light section. Nothing else fills a page.
2. One huge headline in Oswald 700 capitals against one tiny `label`. The jump in size is the style.
3. The logo from `assets/Logos`, or the Lockup component where the name is live text.
4. One signature line. One main button.
5. Colour arrives as haze, a thin line or a lifted phrase. Never as a flat area.

## Content

The full guide is `VALODA.md`. Read it before writing any text. In short:

- Latvian first, to one person, as tu. Short sentences that sound like talking.
- A coach who helps, in the first person: palīdzēšu, pielāgošu, laicīgi pamanu.
- His title is Fitnesa un mentālās veiktspējas treneris. Never arhitekts.
- Short hyphens (-), no exclamation marks, no emoji. Prices as 150 €.
- Proof is a number that can be checked, one or two in a paragraph.
- No words of a psychologist or therapist.
- He is doktorants sporta zinātnē at RSU. Never Dr. or PhD after the name.

Copy that sounds right:

> Tavs fitness ir tavu pēdējo 1000 izvēļu summa.

> Iknedēļas atskaite: es laicīgi pamanu, kad tev nesanāk.

> Pro atlēta rezultāti bez pro atlēta grafika.

## Colour

- On `ink`: `bone` for headlines, `bone-2` for text, `bone-3` for captions.
- On `bone`: `ink` or `ink-on-bone` for headlines, `text-on-bone` for text, `mute-on-bone` for captions, `oxblood` for labels.
- `orange` is for the square, bullets, euro signs, active numbers and offer titles on `ink`. It is too light for text on `bone`, where `red` takes over.
- `red` and `oxblood` live in gradients and deep sections. Neither works as small text on `ink`.
- Gradients run from dark to light. Use `signature` for lines, `sig-d` and `sig-l` for a phrase in a headline, `sig-v` for numbers.
- The signature line and the colour haze never meet in one area.
- A status needs words beside it. There is no green or separate error red in this system.

## Type

- Anton: the surname, big numbers and product cover titles. The surname is stretched 17%.
- Oswald 700, capitals: every headline, from `section-title` to `item-title`.
- Manrope 700 to 800, capitals, tight spacing (0.05em): every small label, date, price note, caption, badge and button, digits included. Small wide-spaced Oswald is out: it reads thin and long.
- IBM Plex Mono: KRISTERS in the logo (Light) and the top bar of the home page (Bold). Nothing else.
- Manrope: everything people read.
- Fraunces italic: one closing principle per page and nothing else.
- Keep headline line-height at 1.1 or more. Where Ķ, Ļ, Ņ or Ģ sits right above Ā, Ē, Ī or Ū, go up to 1.28 or break the line elsewhere. `section-title` is tighter, so keep it on one line.

## Layout and shape

- Square, strict layouts. The only softening is a small radius: `radius-card` on photos and cards, `radius-panel` on panels, `radius-button` on buttons.
- Content sits in `wrap` with `gutter` at the sides. Sections breathe with `section-space`.
- Dark and light sections meet through SectionTransition, never at a straight edge and never with a rule.
- Panels are a faint bone veil with a 1px `edge`. Depth is `lift`. Only the leading offer gets `glow-elite`.

## Digital plans

The Fitnesa pamati plan (`assets/Digital products`) is the model for everything a client reads.

- Pages are phone-wide and as long as they need to be, not A4.
- Chapters alternate between near-white and black with grain, and melt into each other in the same streaks as the website.
- Each chapter opens with a two-line Oswald title, its outlined number behind it on the right, and a short signature line below.
- The text sits in clear rows: a small picture on the left, then title, a small `label` line, one or two sentences. Hairlines between rows.
- What matters most goes into a black or `oxblood` panel with rounded corners. At most two side by side.
- `orange` marks the active thing: the current zone, the next step, an arrow. On white, small labels are `oxblood`.
- Photos are tinted warm, red or orange, in rounded tiles. Sources stand under the claim they support, small and linked.

## Photos

- On the website and in plans: colour, low key, warm blacks, muted saturation, grain.
- On covers, the banner and the home hero: black and white cut-out with an orange rim light, horizontal glitch streaks and a vertical outlined ANSONERI behind it.
- Full-width photos fade into the ground at their edges.
- Show client photos, names or plans only with that person's permission. None are stored here.

## Motion

- Steady and quiet. The button edge turns once in 7 seconds, the light on the leading offer once in 8.
- Content rises 28px and fades in over 0.9 seconds. The signature line draws from the left.
- With reduced motion everything is simply in place.

## Icons

- `assets/Icons`: 24px line icons, 1.5px stroke, round ends, drawn in `orange`. For interface use in `bone`, draw them inline.
- `assets/Product icons`: small glowing pictures on black tiles, for plans, gift cards and product pages. Do not mix the two sets in one row.

## Not a reference

Coach Toms work, RSU material, Fitman Branding, client plans from before autumn 2026, the older covers, and the look of the earlier "Kristers Ansons" design system. This system replaces it. Its language has been carried over and brought up to date.
