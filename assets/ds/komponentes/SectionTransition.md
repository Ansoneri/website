# SectionTransition

How a dark section becomes a light one: black, oxblood, red, orange, peach, bone, in horizontal streaks.

- `.band--to-bone` at the top of a light section, `.band--to-ink` at its end. Height: `clamp(320px, 38vw, 600px)`, 210px on phones.
- Text never starts inside the band. Leave the whole band empty.
- Never a straight edge or a rule between grounds. Two dark sections simply run on.
- On the live page both bands are the background of `.lite` itself; here they are separate blocks so they can be placed anywhere. The images are in `assets/Transitions`.
- The home page uses the softer `wipe-down-soft-d.webp` and `wipe-up-soft-t.webp`, moved by scroll.

Classes: `.band--to-bone, .band--to-ink`. Static rendition: plain markup styled by `components/bundle.css`, taken from the live pages.
