"""
Desktop Automation Service.
Controls applications, simulates input, manages windows.
Requires user confirmation for sensitive actions.
"""
import logging
import subprocess
import sys
from typing import Optional, Dict, Any

from core.config import settings

logger = logging.getLogger(__name__)

SENSITIVE_ACTIONS = {
    "delete_file", "send_message", "send_email",
    "submit_form", "execute_shell", "uninstall_app"
}


class AutomationService:
    """Desktop and application automation via pyautogui + subprocess."""

    async def open_application(self, app_name: str) -> bool:
        """Open a desktop application by name."""
        logger.info(f"Opening application: {app_name}")
        try:
            if sys.platform == "win32":
                subprocess.Popen(["start", app_name], shell=True)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-a", app_name])
            else:
                subprocess.Popen([app_name])
            return True
        except Exception as e:
            logger.error(f"Failed to open {app_name}: {e}")
            return False

    async def close_application(self, app_name: str) -> bool:
        """Close application by name."""
        try:
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/F", "/IM", f"{app_name}.exe"], check=True)
            else:
                subprocess.run(["pkill", "-f", app_name], check=True)
            return True
        except Exception as e:
            logger.error(f"Failed to close {app_name}: {e}")
            return False

    async def type_text(self, text: str):
        """Type text at current cursor position."""
        import pyautogui
        pyautogui.typewrite(text, interval=0.02)

    async def click(self, x: int, y: int, button: str = "left"):
        """Click at screen coordinates."""
        import pyautogui
        pyautogui.click(x, y, button=button)

    async def hotkey(self, *keys: str):
        """Press keyboard shortcuts (e.g., 'ctrl', 'c')."""
        import pyautogui
        pyautogui.hotkey(*keys)

    async def execute_action(
        self,
        action: str,
        params: Dict[str, Any],
        confirmed: bool = False,
    ) -> Dict[str, Any]:
        """
        Execute an automation action.
        Sensitive actions require explicit confirmation.
        """
        if action in SENSITIVE_ACTIONS and not confirmed:
            return {
                "status": "confirmation_required",
                "action": action,
                "params": params,
                "message": f"⚠️ Sensitive action '{action}' requires your confirmation.",
            }

        method = getattr(self, action, None)
        if method is None:
            return {"status": "error", "message": f"Unknown action: {action}"}

        result = await method(**params)
        return {"status": "success", "result": result}

    async def execute_shell(self, command: str, confirmed: bool = False) -> str:
        """Execute shell command. Always requires confirmation."""
        if not confirmed and settings.REQUIRE_CONFIRMATION_FOR_SENSITIVE:
            raise PermissionError("Shell execution requires user confirmation.")
        proc = await __import__("asyncio").create_subprocess_shell(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        return stdout.decode() + stderr.decode()


automation_service = AutomationService()
