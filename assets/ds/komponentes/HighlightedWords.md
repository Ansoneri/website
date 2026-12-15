# HighlightedWords

One phrase lifted out of a headline or a paragraph with the signature colours.

- Headline on ink: `.gk` (`sig-d`). Headline on bone: `.grad-dark` (`sig-l`). Inside text: `.hl`, which switches by ground.
- At most one phrase per headline and two per paragraph. Mark the idea, not a filler word; punctuation goes inside the span, "un" between two phrases stays plain.
- The sentence has to work without colour: the edge stops of the gradients are below 4.5:1 (see `words-on-ink` and `words-on-bone`).

Classes: `.gk, .grad-dark, .hl`. Static rendition: plain markup styled by `components/bundle.css`, taken from the live pages.
