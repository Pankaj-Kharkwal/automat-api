
from typing import Any, Dict, List, Optional, Type
from pydantic import BaseModel, Field

class EchoParams(BaseModel):
    message: Optional[str] = Field(default=None, description="If empty, echoes input data.")

class SumParams(BaseModel):
    numbers: List[float] = Field(default_factory=list, description="List of numbers to sum.")

class HttpGetParams(BaseModel):
    url: str = Field(description="HTTP or HTTPS URL to fetch.")

class SearxParams(BaseModel):
    query: str
    language: Optional[str] = None
    categories: Optional[List[str]] = None
    engines: Optional[List[str]] = None
    safesearch: Optional[int] = 1
    limit: int = 10

class AzureChatParams(BaseModel):
    system: Optional[str] = None
    prompt: Optional[str] = None
    messages: Optional[List[Dict[str, Any]]] = None
    deployment: Optional[str] = None

def _schema(model: Optional[Type[BaseModel]]):
    if not model: return {"params":[]}
    schema = model.model_json_schema()
    props = schema.get("properties", {})
    req = set(schema.get("required", []) or [])
    out = []
    for k, p in props.items():
        out.append({
            "name": k,
            "type": p.get("type","object"),
            "required": k in req,
            "default": p.get("default"),
            "description": p.get("description"),
        })
    return {"params": out}

def _mf(t, label, summary, model=None, docs_url=None, examples=None):
    m = {"type": t, "label": label, "summary": summary, "docs_url": docs_url, "params": [], "examples": examples or []}
    m["params"] = _schema(model)["params"]
    return m

REGISTRY: Dict[str, Dict[str, Any]] = {
    "echo": _mf("echo", "Echo", "Echoes a message (or input).", EchoParams, examples=[{"title":"Hello","params":{"message":"Hi"}}]),
    "sum": _mf("sum", "Sum", "Sums a list of numbers.", SumParams, examples=[{"title":"1+2+3","params":{"numbers":[1,2,3]}}]),
    "http_get": _mf("http_get", "HTTP GET", "Fetch a URL and return JSON or text.", HttpGetParams, docs_url="https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods/GET"),
    "searxng_search": _mf("searxng_search", "Web Search (SearXNG)", "Meta-search the web.", SearxParams, docs_url="https://docs.searxng.org/"),
    "scrape_urls": _mf("scrape_urls", "Scrape URLs", "Scrape and extract text from URLs."),
    "azure_chat": _mf("azure_chat", "Azure OpenAI (Chat)", "Chat completions via Azure OpenAI.", AzureChatParams, docs_url="https://learn.microsoft.com/azure/ai-services/openai/")
}

def list_manifests(): return list(REGISTRY.values())
def get_manifest(bt: str): return REGISTRY.get(bt)

def validate_params(bt: str, params: Dict[str, Any]):
    mapping = {"echo": EchoParams, "sum": SumParams, "http_get": HttpGetParams, "searxng_search": SearxParams, "azure_chat": AzureChatParams}
    model = mapping.get(bt)
    if not model: return {"ok": True}
    try:
        model(**(params or {}))
        return {"ok": True}
    except Exception as e:
        errors = getattr(e, "errors", lambda: [{"msg": str(e)}])()
        return {"ok": False, "errors": errors}
