# CtaButton

The main button: black core, bone text, a gradient edge that turns slowly around it.

- One `.cta` per view for the step that matters, `.cta--ghost` beside it for the quieter one, `.cta--sm` in the top bar.
- Never fill a button with orange. The main button keeps its `ink` core on bone; `.cta--ghost` turns into bone with an ink label and a thin ink edge.
- Label in `button`, uppercase, two or three words, first person where it fits: Sazinies, Pieteikties, Pilnais profils. An arrow only when it leads on.
- 56px high (54px on home), `radius-button`. Hover brightens the halo and moves the arrow 4px. With reduced motion the edge stands still.
- The focus ring (2px `orange`) is an addition: the pages rely on the browser default.

Classes: `.cta, .cta--ghost, .cta--sm`. Static rendition: plain markup styled by `components/bundle.css`, taken from the live pages.
