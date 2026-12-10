#!/usr/bin/env python3
"""Production batch scheduler for UGC video generation."""

import json
import sys
import logging
from pathlib import Path
from datetime import datetime
from generate_ugc_video import generate_copy, render_video

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('production.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

PROD_DIR = Path(__file__).parent
QUEUE_DIR = PROD_DIR / "queue"
OUTPUT_DIR = PROD_DIR / "ugc-videos"
QUEUE_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

def process_queue(limit: int = None):
    """Process all pending jobs in queue directory."""
    queue_files = sorted(QUEUE_DIR.glob("*.json"))
    if limit:
        queue_files = queue_files[:limit]

    if not queue_files:
        logger.info("Queue empty")
        return

    logger.info(f"Processing {len(queue_files)} jobs")

    succeeded = 0
    failed = 0

    for queue_file in queue_files:
        try:
            data = json.loads(queue_file.read_text())
            brief = data["brief"]
            name = data.get("name", f"ugc_{datetime.now().strftime('%Y%m%d_%H%M%S')}")

            logger.info(f"Processing: {name}")

            # Generate copy
            copy = generate_copy(brief)
            logger.debug(f"Generated: {copy}")

            # Render video
            video_path = render_video(copy, name)
            logger.info(f"✓ Complete: {video_path}")

            # Archive job
            archive_file = QUEUE_DIR / f".{queue_file.name}.done"
            queue_file.rename(archive_file)

            succeeded += 1

        except Exception as e:
            logger.error(f"✗ Failed: {queue_file.name} - {e}")
            failed += 1

            # Move to failed queue
            failed_file = QUEUE_DIR / f".{queue_file.name}.failed"
            queue_file.rename(failed_file)

    logger.info(f"Summary: {succeeded} succeeded, {failed} failed")
    return succeeded, failed

def submit_job(brief: str, name: str = None):
    """Add a job to the queue."""
    if not name:
        name = f"ugc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    job = {"brief": brief, "name": name}
    queue_file = QUEUE_DIR / f"{name}.json"

    queue_file.write_text(json.dumps(job, indent=2))
    logger.info(f"Submitted: {name}")

def status():
    """Show queue status."""
    pending = len(list(QUEUE_DIR.glob("*.json")))
    done = len(list(QUEUE_DIR.glob(".*.done")))
    failed = len(list(QUEUE_DIR.glob(".*.failed")))

    print(f"Queue Status:")
    print(f"  Pending: {pending}")
    print(f"  Done: {done}")
    print(f"  Failed: {failed}")

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  prod_scheduler.py process [limit]  - Process queue")
        print("  prod_scheduler.py submit <brief> [name] - Submit job")
        print("  prod_scheduler.py status - Show queue status")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "process":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
        process_queue(limit)
    elif cmd == "submit":
        brief = sys.argv[2]
        name = sys.argv[3] if len(sys.argv) > 3 else None
        submit_job(brief, name)
    elif cmd == "status":
        status()
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)

if __name__ == "__main__":
    main()
