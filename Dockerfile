FROM python:3.11-slim

# Install Blender and dependencies
RUN apt-get update && apt-get install -y \
    blender curl git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy code
COPY render_pipeline.py rust_bridge.py security_check.py metrics.py ./
COPY src ./src
COPY Cargo.toml ./

# Build Rust binary (requires Rust toolchain; production would use pre-built)
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y && \
    . $HOME/.cargo/env && \
    cargo build --release 2>/dev/null || echo "Pre-built Rust binary expected"

# Default: run monitoring dashboard every minute
CMD ["sh", "-c", "while true; do python3 monitor.py; sleep 60; done"]
