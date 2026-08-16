#!/usr/bin/env python
"""Launch Temporal worker: python scripts/run_worker.py"""

import asyncio

from apps.workflows.worker import main


if __name__ == "__main__":
    asyncio.run(main())
