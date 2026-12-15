# PhotoFrame

A photo with slightly rounded corners, film grain and an optional caption pill.

- Colour photos, low key: warm blacks, reduced saturation, grain at `grain-photo`. `radius-card`.
- Caption in `photo-caption`, bottom left, at most two short lines: what, where, when.
- Full-width photos lose their edges into the ground instead of ending in a frame.
- The consumer supplies the image, its alt text and a crop (`object-position`).

Classes: `.ph, figcaption`. Static rendition: plain markup styled by `components/bundle.css`, taken from the live pages.
