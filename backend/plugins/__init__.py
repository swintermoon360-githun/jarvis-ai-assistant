"""
Plugin system for Jarvis.
Drop a plugin file in this directory to extend functionality.
Each plugin must implement the JarvisPlugin interface.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class JarvisPlugin(ABC):
    """Base class for all Jarvis plugins."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin name."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """What this plugin does."""
        ...

    @property
    def trigger_keywords(self) -> list:
        """Keywords that trigger this plugin."""
        return []

    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the plugin logic."""
        ...


class PluginManager:
    """Manages plugin registration and dispatch."""

    def __init__(self):
        self._plugins: Dict[str, JarvisPlugin] = {}

    def register(self, plugin: JarvisPlugin):
        self._plugins[plugin.name] = plugin

    def get(self, name: str) -> Optional[JarvisPlugin]:
        return self._plugins.get(name)

    def find_by_keyword(self, text: str) -> Optional[JarvisPlugin]:
        text_lower = text.lower()
        for plugin in self._plugins.values():
            if any(kw in text_lower for kw in plugin.trigger_keywords):
                return plugin
        return None

    async def dispatch(self, text: str, input_data: Dict[str, Any]) -> Optional[Dict]:
        plugin = self.find_by_keyword(text)
        if plugin:
            return await plugin.execute(input_data)
        return None


plugin_manager = PluginManager()
