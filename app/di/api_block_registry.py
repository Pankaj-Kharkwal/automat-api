"""
API-only Block Registry for containerized deployment
Provides basic block registry functionality without worker dependencies
"""

from typing import Dict, Any, List, Optional, Type
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class BlockManifest:
    """Basic block manifest for API registry"""
    name: str
    description: str = ""
    version: str = "1.0.0" 
    author: str = "PankhAI"
    category: str = "general"
    tags: List[str] = None
    config_schema: Dict[str, Any] = None
    input_schema: Dict[str, Any] = None
    output_schema: Dict[str, Any] = None
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.config_schema is None:
            self.config_schema = {"type": "object", "properties": {}}
        if self.input_schema is None:
            self.input_schema = {"type": "object"}
        if self.output_schema is None:
            self.output_schema = {"type": "object"}
        if self.dependencies is None:
            self.dependencies = []

class APIBlockRegistry:
    """Simplified block registry for API-only deployment"""
    
    def __init__(self):
        self._blocks: Dict[str, Dict[str, Any]] = {}
        self._manifests: Dict[str, BlockManifest] = {}
        self._enabled_blocks: set = set()
        self._config_overrides: Dict[str, Dict[str, Any]] = {}
        
        # Initialize with built-in blocks
        self._init_builtin_blocks()
    
    def _init_builtin_blocks(self):
        """Initialize built-in blocks from the infrastructure registry"""
        from app.infrastructure.blocks.registry import REGISTRY
        
        builtin_manifests = {
            "echo": BlockManifest(
                name="Echo Block",
                description="Echoes input message or data",
                category="utility",
                tags=["echo", "utility", "basic"],
                config_schema={
                    "type": "object", 
                    "properties": {
                        "message": {"type": "string", "description": "Message to echo"}
                    }
                }
            ),
            "sum": BlockManifest(
                name="Sum Block", 
                description="Sums a list of numbers",
                category="math",
                tags=["math", "arithmetic", "utility"],
                config_schema={
                    "type": "object",
                    "properties": {
                        "numbers": {
                            "type": "array", 
                            "items": {"type": "number"},
                            "description": "Numbers to sum"
                        }
                    },
                    "required": ["numbers"]
                }
            ),
            "http_get": BlockManifest(
                name="HTTP GET Block",
                description="Fetch data from HTTP/HTTPS URLs", 
                category="network",
                tags=["http", "network", "web"],
                config_schema={
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL to fetch"}
                    },
                    "required": ["url"]
                }
            ),
            "searxng_search": BlockManifest(
                name="SearXNG Search Block",
                description="Web search using SearXNG meta-search engine",
                category="ai",
                tags=["search", "web", "ai"],
                dependencies=["httpx"],
                config_schema={
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"},
                        "limit": {"type": "integer", "default": 10, "description": "Max results"}
                    },
                    "required": ["query"]
                }
            ),
            "scrape_urls": BlockManifest(
                name="URL Scraper Block", 
                description="Extract content from web pages",
                category="ai",
                tags=["scraping", "web", "content"],
                dependencies=["httpx", "beautifulsoup4"],
                config_schema={
                    "type": "object",
                    "properties": {
                        "urls": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "URLs to scrape"
                        },
                        "max_chars_per_doc": {"type": "integer", "default": 4000}
                    }
                }
            ),
            "azure_chat": BlockManifest(
                name="Azure OpenAI Chat Block",
                description="AI chat completions via Azure OpenAI",
                category="ai", 
                tags=["openai", "chat", "ai"],
                dependencies=["httpx"],
                config_schema={
                    "type": "object",
                    "properties": {
                        "prompt": {"type": "string", "description": "Chat prompt"},
                        "system": {"type": "string", "description": "System message"},
                        "temperature": {"type": "number", "default": 0.2}
                    }
                }
            )
        }
        
        for block_type, manifest in builtin_manifests.items():
            self._blocks[block_type] = REGISTRY.get(block_type, {})
            self._manifests[block_type] = manifest
            self._enabled_blocks.add(block_type)
        
        logger.info(f"Initialized API registry with {len(self._blocks)} built-in blocks")
    
    def list_blocks(self, category: Optional[str] = None, enabled_only: bool = True) -> List[str]:
        """List available blocks"""
        blocks = self._enabled_blocks if enabled_only else set(self._blocks.keys())
        
        if category:
            blocks = [
                block_type for block_type in blocks
                if self._manifests.get(block_type, BlockManifest("")).category == category
            ]
            
        return sorted(blocks)
    
    def get_manifest(self, block_type: str) -> Optional[BlockManifest]:
        """Get block manifest"""
        return self._manifests.get(block_type)
    
    def get_block_info(self, block_type: str) -> Dict[str, Any]:
        """Get comprehensive block information"""
        if block_type not in self._blocks:
            raise ValueError(f"Unknown block type: {block_type}")
            
        manifest = self._manifests[block_type]
        
        return {
            "type": block_type,
            "manifest": {
                "name": manifest.name,
                "description": manifest.description,
                "version": manifest.version,
                "author": manifest.author,
                "category": manifest.category,
                "tags": manifest.tags,
                "dependencies": manifest.dependencies
            },
            "enabled": block_type in self._enabled_blocks,
            "plugin_path": "built-in",
            "last_modified": None,
            "load_error": None
        }
    
    def create_block(self, block_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a block instance (returns configuration for execution)"""
        if block_type not in self._enabled_blocks:
            raise ValueError(f"Block {block_type} is not enabled")
            
        if block_type not in self._blocks:
            raise ValueError(f"Unknown block type: {block_type}")
        
        # Apply config overrides
        final_params = params.copy()
        if block_type in self._config_overrides:
            final_params.update(self._config_overrides[block_type])
        
        return {
            "type": block_type,
            "params": final_params,
            "manifest": self._manifests[block_type]
        }
    
    async def enable_block(self, block_type: str):
        """Enable a block"""
        if block_type in self._blocks:
            self._enabled_blocks.add(block_type)
            logger.info(f"Enabled block: {block_type}")
    
    async def disable_block(self, block_type: str):
        """Disable a block"""
        self._enabled_blocks.discard(block_type)
        logger.info(f"Disabled block: {block_type}")
    
    async def unregister_block(self, block_type: str):
        """Unregister a block (not supported in API-only mode)"""
        logger.warning(f"Unregister not supported for built-in block: {block_type}")
        
    async def discover_all_plugins(self):
        """Discover plugins (not supported in API-only mode)"""
        logger.info("Plugin discovery not available in API-only mode")
    
    def set_config_override(self, block_type: str, config: Dict[str, Any]):
        """Set configuration override for a block type"""
        self._config_overrides[block_type] = config
        logger.info(f"Set config override for {block_type}: {config}")
    
    def get_registry_stats(self) -> Dict[str, Any]:
        """Get registry statistics"""
        categories = list(set(
            manifest.category for manifest in self._manifests.values()
        ))
        
        return {
            "total_blocks": len(self._blocks),
            "enabled_blocks": len(self._enabled_blocks), 
            "plugins_loaded": 0,  # API registry doesn't have plugins
            "categories": categories,
            "hot_reload_enabled": False,
            "registry_type": "api_builtin"
        }

# Global registry instance  
_api_registry: Optional[APIBlockRegistry] = None

async def init_api_registry() -> APIBlockRegistry:
    """Initialize the API-only registry"""
    global _api_registry
    _api_registry = APIBlockRegistry()
    logger.info("API block registry initialized successfully")
    return _api_registry

def get_api_registry() -> APIBlockRegistry:
    """Get the API registry instance"""
    global _api_registry
    if _api_registry is None:
        raise RuntimeError("API block registry not initialized")
    return _api_registry