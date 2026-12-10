#!/bin/bash
# Start Ollama and display status

echo "🚀 Starting Ollama..."
brew services start ollama

# Wait for Ollama to be ready
for i in {1..30}; do
  if curl -s http://127.0.0.1:11434/api/tags > /dev/null 2>&1; then
    echo "✓ Ollama running on localhost:11434"

    # Check mistral:7b is available
    if curl -s http://127.0.0.1:11434/api/tags | grep -q "mistral:7b"; then
      echo "✓ mistral:7b model loaded"
    else
      echo "⚠ mistral:7b not found, pulling..."
      ollama pull mistral:7b
    fi
    exit 0
  fi
  sleep 1
done

echo "✗ Ollama failed to start"
exit 1
