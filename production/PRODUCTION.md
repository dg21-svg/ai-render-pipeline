# UGC Creator Pipeline — Production Deployment

## Overview
Queue-based production system for handling client UGC video orders.

## Architecture

```
Client Request
    ↓
Submit Job (JSON) → Queue Directory
    ↓
Scheduler (hourly cron)
    ↓
Process Queue → Render Videos → Output Directory
    ↓
Client Downloads MP4
```

## Setup

### 1. Initialize Production Environment
```bash
cd production/
mkdir -p queue  # Job queue
# ugc-videos/ already exists for output
```

### 2. Configure Automated Scheduler
Add to crontab (run every hour):
```bash
crontab -e
# Add this line:
0 * * * * cd /Users/dg21/ai-render-pipeline/production && python3 prod_scheduler.py process 10
```

This processes up to 10 jobs per hour (adjustable).

### 3. Configure Logging
Logs to: `production/production.log`
- All jobs tracked (succeeded, failed, duration)
- Error details for debugging

## Usage

### Submit a Job (via API, form, or CLI)
```bash
python3 prod_scheduler.py submit "Sustainable phone case, waterproof, premium" eco-phone-case
# Creates: queue/eco-phone-case.json
```

### Process Queue Manually
```bash
python3 prod_scheduler.py process
# Processes all pending jobs
```

Or limit to N jobs:
```bash
python3 prod_scheduler.py process 5
```

### Check Queue Status
```bash
python3 prod_scheduler.py status
# Output:
# Queue Status:
#   Pending: 3
#   Done: 25
#   Failed: 1
```

## Job Format

Submit jobs as JSON in `queue/`:
```json
{
  "brief": "Wireless earbuds, 30hr battery, ANC",
  "name": "premium-earbuds"
}
```

Outputs to: `ugc-videos/premium-earbuds.mp4`

## Monitoring

### Log Location
```bash
tail -f production.log
```

### Output Directory
```bash
ls -lh ugc-videos/
# Shows all generated videos, ready for download
```

## Pricing Example

**Per-Video Model**:
- Cost to produce: Free (Ollama)
- Sell at: $20-50 per video
- Throughput: 10 videos/hour
- Revenue potential: $200-500/hour

**Monthly (100 orders/day)**:
- 3,000 videos/month
- At $25 each = $75,000/month

## Integration Points

### Web Form
Create a simple form that submits briefs:
```html
<form action="/api/submit" method="POST">
  <textarea name="brief" placeholder="Product description..."></textarea>
  <input type="text" name="name" placeholder="Video name">
  <button>Generate Video</button>
</form>
```

Backend creates JSON file in `queue/`

### Payment Processing
1. User submits video order + pays
2. Submit job to queue
3. Scheduler processes when available
4. Send MP4 download link to user

### Webhooks (Optional)
Add notifications:
```python
# After successful render:
webhook_url = data.get("webhook_url")
requests.post(webhook_url, json={"status": "complete", "url": video_path})
```

## Troubleshooting

### Queue Not Processing
```bash
# Check cron is running
crontab -l

# Run manually to see errors
python3 prod_scheduler.py process

# Check logs
tail -100 production.log
```

### Job Failed
1. Check `production.log` for error
2. Job moved to `queue/.jobname.json.failed`
3. Fix issue, re-submit with `prod_scheduler.py submit`

### Slow Renders
- Ollama running? `ollama serve` in another terminal
- Check system resources: `top` or `Activity Monitor`
- Reduce concurrent jobs in cron (lower the limit)

## Scaling

### Horizontal (Multiple Machines)
```bash
# On each machine, same setup:
cd /path/to/production
python3 prod_scheduler.py process 5
# (via cron on each machine)
```

Shared queue via NFS:
```bash
# Mount shared queue directory
mount_volume /shared/queue production/queue
```

### Vertical (Faster Machine)
Increase limit in cron:
```bash
0 * * * * python3 prod_scheduler.py process 20  # Was 10
```

## Production Checklist

- [ ] Ollama running and tested
- [ ] Cron job configured and tested
- [ ] Log file writable
- [ ] queue/ and ugc-videos/ directories exist
- [ ] Test: Submit job, verify it processes
- [ ] Monitor: Check logs after first few runs
- [ ] Backup: Queue directory backed up daily
- [ ] Payment: Integrate with payment processor
- [ ] Download: Setup MP4 delivery mechanism

## Example Workflow

```bash
# 1. User orders "blue water bottle" video for $30
# 2. Backend submits job:
python3 prod_scheduler.py submit "Blue stainless steel water bottle, 32oz, insulated" water-bottle-123

# 3. Scheduler picks it up (hourly cron)
# 4. Generates: "EcoHydrate Blue | Keep Water Cool, Keep Planet Cool | Shop Now"
# 5. Renders to: ugc-videos/water-bottle-123.mp4

# 6. Backend sends download link to user
# 7. User downloads video, posts to TikTok
# 8. Done
```

## Status Commands

```bash
# See what's pending
ls queue/*.json | wc -l

# See successes
ls queue/.*.done | wc -l

# See failures
ls queue/.*.failed | wc -l

# Latest output videos
ls -lh ugc-videos/ | tail -20
```
