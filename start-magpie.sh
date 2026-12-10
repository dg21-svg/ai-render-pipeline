#!/bin/bash
# Start MAGPIE gateway (LLM provider failover pooling)

echo "[*] Starting MAGPIE gateway..."
echo "[*] You'll need to configure MAGPIE with API keys:"
echo "    1. Add Claude API key: Settings > Providers > Anthropic"
echo "    2. Add Kimi API key (optional): Settings > Providers > Kimi"
echo ""

# Start MAGPIE web gateway on http://localhost:3000
# (or http://localhost:3001, check output for actual port)
magpie web --addr localhost:3000 --no-open &
MAGPIE_PID=$!

echo "[✓] MAGPIE started (PID: $MAGPIE_PID)"
echo "[*] Open browser or test: curl http://localhost:3000"
echo "[*] To use in pipeline: python3 render_pipeline.py 'a cube' --magpie"
echo ""
echo "Press Ctrl+C to stop"

wait $MAGPIE_PID
