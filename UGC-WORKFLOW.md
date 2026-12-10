# UGC Creator Workflow with HyperFrames

## Overview
HyperFrames generates short-form video content (MP4) from HTML/CSS compositions. Perfect for templated UGC ads, product showcases, and batch video generation.

## Quick Start

### Edit the template
```bash
cd hyperframes-templates
# Edit index.html to change:
# - Product name
# - Tagline
# - CTA button text
# - Colors (--accent, --bg, --text)
```

### Preview live
```bash
cd hyperframes-templates
npx hyperframes preview
# Opens http://localhost:3002/#project/my-first-ugc-video
```

### Render to MP4
```bash
cd hyperframes-templates
npx hyperframes render --quality standard --fps 30
# Output: renders/my-first-ugc-video_TIMESTAMP.mp4
# Copy to: ../ugc-videos/
```

## Template Structure
- **Product name**: 96px, slides in from left at 0s
- **Tagline**: 48px accent color, fades in at 2s
- **CTA button**: Scales in at 10s, full duration 15s

## Batch Production
To generate 50 product variations:
1. Duplicate `hyperframes-templates/index.html` → `index-product-2.html`
2. Edit product details
3. Run `npx hyperframes render` for each
4. All MP4s saved to `ugc-videos/`

## Integration with ai-render-pipeline
Future: pipe Claude-generated product copy from `magpie_lvm.py` into HyperFrames templates to fully automate UGC generation.

## Files
- `hyperframes-templates/` — Source template (edit and render)
- `ugc-videos/` — Output MP4 files (ready to upload)

## Requirements
- Node.js 22+ (already installed)
- 5-10 seconds per 15-second render (hardware GPU)
- File size: ~130 KB per 15-second video
