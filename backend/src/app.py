"""Application entrypoint mirroring BiblioCloud's backend/src/app.ts."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from src.config.envs import envs
from src.presentation.routes.app_routes import create_app_router
from src.presentation.server import Server


def main() -> None:
    server = Server(port=envs.PORT, routes=create_app_router())
    server.start()


if __name__ == "__main__":
    main()
