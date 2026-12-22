# Profile assets

| File | Status | Notes |
| :--- | :--- | :--- |
| `banner.svg` | ✅ Ready | Animated blue hero banner (1280×320). Self-hosted — no third-party service. |
| `divider.svg` | ✅ Ready | Blue gradient divider used between sections. |
| `pixel-avatar.svg` | ✅ Ready | Original pixel-art anime avatar for the About section (480×480), drawn on a 48×48 grid. No embedded photo or external assets. |
| `owl.jpg` | ✅ Original | The original 1200×800 owl image, kept unmodified. |
| `owl-card.svg` | ✅ Ready | Blue-framed 460×460 card (rounded corners + blue glow) used in the streak section. Built from a square crop of `owl.jpg` (focus on the owl, original appearance preserved); the JPEG is embedded so it renders reliably on GitHub. |
| `contributions-light.svg` | ✅ Ready | Blue contribution heatmap, light theme. Generated from the GitHub GraphQL API. |
| `contributions-dark.svg` | ✅ Ready | Blue contribution heatmap, dark theme. |

Regenerate the contribution heatmaps any time with:

```bash
python3 scripts/update_contributions.py
```
