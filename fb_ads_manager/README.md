# FB Ads Manager

Automate Facebook/Instagram ad operations with 8 powerful workflows.

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure Meta API credentials
python -m fb_ads_manager.cli auth
# Enter your Meta Access Token and Ad Account ID (ACT_XXXXX)
```

**Get credentials:**
1. Go to https://developers.facebook.com/apps
2. Create app → "Manage Ads"
3. Generate long-lived token: Tokens → Ads Account ID
4. Copy token (starts with `EAA...`)

## Workflows

### 1. 📊 **Audit** - Find Wasted Spend
```bash
python -m fb_ads_manager.cli audit
```
Analyzes ROAS, CPR, and CTR across all campaigns. Shows which ones are bleeding money.

**Output:**
- ROAS by campaign (target: 2.0+)
- CPC analysis
- Flags underperformers (ROAS < 1.5)

---

### 2. 🔍 **Spy** - Analyze Competitors
```bash
python -m fb_ads_manager.cli spy --competitor example.com
```
Finds the longest-running ads from competitors. Reverse-engineers winning angles and creatives.

**Output:**
- Competitor ads ranked by spend
- Creative analysis
- Winning messaging patterns

---

### 3. 🎯 **Signal** - Fix Conversion Tracking
```bash
python -m fb_ads_manager.cli signal
```
Audits Event Match Quality on Meta pixels. Provides checklist to reach EMQ 6.5+/10.

**Output:**
- Current pixel setup status
- Event Match Quality score
- Specific fixes (offline matching, hashing, CAPI)

---

### 4. 🎨 **Angles** - Setup 10-15 Ad Variations
```bash
python -m fb_ads_manager.cli angles
```
Creates 15 different ad angles (personas, messaging, CTAs). Each gets its own landing page variant.

**Angles included:**
- Busy Professionals
- Budget Conscious
- Feature Seekers
- Social Proof
- Free Trial
- ROI Focused
- Enterprise
- Local Business
- Integration
- Security
- Speed
- Support
- Educational
- Limited Time
- Testimonial

---

### 5. 🚀 **Launch** - Deploy Campaign
```bash
python -m fb_ads_manager.cli launch \
  --campaign "Q1 Campaign" \
  --budget 1000 \
  --audience AUD_123456 \
  --creative CRE_123456
```
Builds full campaign (campaign → adset → ads). Shows preview, launches when approved.

**Output:**
- Campaign setup plan
- Targeting validation
- Budget allocation
- Status: PAUSED (review before go-live)

---

### 6. 🔄 **Refresh** - Weekly Ad Rotation
```bash
python -m fb_ads_manager.cli refresh --adset ADS_123456
```
Analyzes ad performance, pauses bottom 20%, creates fresh variants. Prevents ad fatigue.

**Output:**
- Ad performance ranking by CTR
- Bottom 20% (candidates to pause)
- Refresh recommendations

---

### 7. ⚙️ **Rules** - Automatic Pausing & Scaling
```bash
python -m fb_ads_manager.cli rules --preset moderate
```
Sets up automated rules: pause underperformers, scale winners. Runs 24/7.

**Presets:**
- **Aggressive:** Pause CPC > $2, scale ROAS > 2.5x
- **Moderate:** Pause CPC > $3, scale ROAS > 2.0x (default)
- **Conservative:** Pause CPC > $5, scale ROAS > 1.8x

---

### 8. 📈 **Report** - Morning Summary
```bash
python -m fb_ads_manager.cli report
```
Yesterday's performance: spend, ROAS, top performers, what needs attention today.

**Output:**
- Total spend and impressions
- Top 3 performers (scale these)
- Bottom 3 (pause or refresh)
- Today's action items

---

## Workflow Sequence

**Daily:**
```bash
python -m fb_ads_manager.cli report        # What happened yesterday
python -m fb_ads_manager.cli audit         # Find underperformers to pause
```

**Weekly:**
```bash
python -m fb_ads_manager.cli spy --competitor topcompetitor.com  # Learn from winners
python -m fb_ads_manager.cli refresh --adset ADS_123             # Rotate ads
```

**Monthly:**
```bash
python -m fb_ads_manager.cli signal        # Check tracking quality
python -m fb_ads_manager.cli angles        # Plan new angles
```

**New Campaign:**
```bash
python -m fb_ads_manager.cli angles               # Setup angles
python -m fb_ads_manager.cli launch ...           # Deploy
python -m fb_ads_manager.cli rules --preset moderate  # Enable automation
```

---

## Metrics to Track

| Metric | Target | Action if Low |
|--------|--------|---------------|
| ROAS | 2.0+ | Pause campaign |
| CTR | 1%+ | Refresh creatives |
| CPC | Varies | Check targeting |
| Event Match Quality | 6.5+/10 | Improve hashing |
| Impressions | Growing | Increase budget |

---

## Troubleshooting

**"No access token"**
```bash
python -m fb_ads_manager.cli auth
```

**"Invalid ad account ID"**
Make sure ID includes `ACT_` prefix, e.g., `ACT_123456789`

**"API errors"**
- Check token hasn't expired (long-lived tokens last 60 days)
- Verify account has active ads
- Check rate limits (Meta API: 200 calls/hour)

---

## Integration with Pipeline

Add to your production workflow:

```python
from fb_ads_manager import morning_report, audit_spend

# In your daily job
performance = morning_report()
waste = audit_spend()

# Alert if ROAS dropped
if performance['roas'] < 1.5:
    send_alert("Ads underperforming")
```

---

## Next Steps

1. ✅ Install and authenticate: `python -m fb_ads_manager.cli auth`
2. ✅ Run morning report: `python -m fb_ads_manager.cli report`
3. ✅ Setup angles: `python -m fb_ads_manager.cli angles`
4. ✅ Launch test campaign with one angle
5. ✅ Monitor daily: `python -m fb_ads_manager.cli report`
6. ✅ Enable auto rules: `python -m fb_ads_manager.cli rules`
