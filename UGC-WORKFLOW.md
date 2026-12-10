# UGC Creator Workflow with HyperFrames

## Overview
Automated end-to-end UGC video generation: product brief → Claude-generated copy → HyperFrames render → MP4 (ready to upload).

## Quick Start

### Generate a single video
```bash
python3 generate_ugc_video.py "Sustainable phone case, waterproof, premium materials" my-phone-case
```

Output: `ugc-videos/my-phone-case.mp4`

**What happens:**
1. Ollama generates copy: product name, tagline, CTA
2. Injects into HyperFrames template
3. Renders to MP4 (5-6 seconds)
4. Saves to `ugc-videos/`

### Batch generate 50+ videos
Create `products.json`:
```json
[
  {"brief": "Sustainable phone case, waterproof, premium", "name": "eco-phone-case"},
  {"brief": "Wireless earbuds, 30hr battery, ANC", "name": "premium-earbuds"},
  {"brief": "Smart watch, fitness tracking, water resistant", "name": "fitness-watch"}
]
```

Then:
```bash
python3 batch_ugc_videos.py products.json
```

Or CSV format (`products.csv`):
```
brief,name
"Sustainable phone case, waterproof, premium",eco-phone-case
"Wireless earbuds, 30hr battery, ANC",premium-earbuds
```

## Manual Editing (if needed)

### Edit the template
```bash
cd hyperframes-templates
# Edit index.html to change colors, fonts, timing
```

### Preview live
```bash
cd hyperframes-templates
npx hyperframes preview
# Opens http://localhost:3002/#project/my-first-ugc-video
```

## Template Structure
- **Product name**: 96px, slides in from left at 0s
- **Tagline**: 48px accent color, fades in at 2s
- **CTA button**: Scales in at 10s, full duration 15s

## LLM Configuration
- **Primary**: Ollama (Mistral 7B) — always available
- **Fallback**: MAGPIE (if started on localhost:3000)
- **Fallback**: Direct Claude API (if configured in magpie_lvm.py)

To use Claude instead of Ollama:
1. Set `ANTHROPIC_API_KEY` environment variable
2. Edit `magpie_lvm.py` to call Claude directly

## Files
- `generate_ugc_video.py` — Single video generation (brief → MP4)
- `batch_ugc_videos.py` — Batch generation from JSON/CSV
- `hyperframes-templates/` — Source template (edit and render)
- `ugc-videos/` — Output MP4 files (ready to upload)

## Performance
- **Per-video time**: 5-6 seconds render + LLM generation time
- **File size**: ~130 KB per 15-second MP4
- **Quality**: 1920×1080 @ 30fps, standard profile
- **Cost**: Free (Ollama), or your API credits (Claude/MAGPIE)

## Examples

```bash
# Single product
python3 generate_ugc_video.py "Ergonomic mouse, wireless, silent clicks" gaming-mouse

# Batch e-commerce (10 products in 1 minute)
python3 batch_ugc_videos.py shopify_catalog.json

# Output: ugc-videos/gaming-mouse.mp4, etc.
# Ready to upload to TikTok, Instagram Reels, YouTube Shorts
```
