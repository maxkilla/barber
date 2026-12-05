---
name: icon-export
description: "Exports SVG icons to PNG. Use when the user asks for PNG versions of icons."
---
# icon-export
1. For each SVG in `icons/`, render a 64x64 PNG with `rsvg-convert -w 64 -h 64`.
2. Save it as `icons/png/<name>.png`.
3. Check it: every SVG has a matching PNG and each PNG is 64x64 (`file icons/png/*.png`). List any that failed.
