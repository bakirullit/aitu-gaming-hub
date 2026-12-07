import logging
from aiogram import Router
from core.context import CoreContext
from core.protocols import PluginProtocol
from plugins.audit.router import setup_audit_routes

logger = logging.getLogger("plugins.audit.plugin")


class AuditPlugin(PluginProtocol):
    name: str = "audit"

    def __init__(self) -> None:
        self._router: Router | None = None

    async def setup(self, core: CoreContext) -> None:
        logger.info("Setting up AuditPlugin...")
        self._router = setup_audit_routes(core)

    async def teardown(self) -> None:
        logger.info("Tearing down AuditPlugin...")

    def get_router(self) -> Router:
        if self._router is None:
            raise RuntimeError("AuditPlugin.setup() must be called before get_router()")
        return self._router

