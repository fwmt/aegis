from typing import List, Dict, Optional
from pydantic import BaseModel

class PromptRef(BaseModel):
    """
    Reference to an externally versioned prompt.
    The core system does not store the prompt text, only its identifier and version.
    """
    system_prompt_id: str
    version: str

class ProviderConfig(BaseModel):
    """
    Configuration for resolving flags.
    Allows specifying Active and Shadow providers per architectural level (L1, L2, L3)
    """
    active_provider: str
    shadow_providers: List[str] = []
    fallback_providers: List[str] = []
    prompt_ref: PromptRef
