from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pydantic import BaseModel

class PipelineContext(BaseModel):
    """Context object that travels through the pipeline."""
    possibility_id: str
    metadata: Dict[str, Any] = {}
    is_halted: bool = False

class IPipelineStep(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    async def execute(self, context: PipelineContext) -> PipelineContext:
        pass

class FixedOrderPipeline:
    """
    A pipeline is versioned, toggleable, and testable.
    """
    def __init__(self, name: str, version: str, steps: List[IPipelineStep], is_active: bool = True):
        self.name = name
        self.version = version
        self.steps = steps
        self.is_active = is_active

    async def run(self, context: PipelineContext) -> PipelineContext:
        if not self.is_active:
            return context
            
        for step in self.steps:
            if context.is_halted:
                break
            context = await step.execute(context)
            
        return context

# The explicit pipelines required by the architecture:

class InputPipeline(FixedOrderPipeline):
    """
    Pipeline: InputPipeline
    Order: IA_INPUT_CLARIFIER -> IA_STRUCTURE_VALIDATOR -> IA_CAPABILITY_CHECKER
    """
    def __init__(self, steps: List[IPipelineStep]):
        super().__init__("InputPipeline", "1.0.0", steps)

class AnalysisPipeline(FixedOrderPipeline):
    """
    Pipeline: AnalysisPipeline
    Order: Debate multiagente existente
    """
    def __init__(self, steps: List[IPipelineStep]):
        super().__init__("AnalysisPipeline", "1.0.0", steps)

class PreCommitPipeline(FixedOrderPipeline):
    """
    Pipeline: PreCommitPipeline
    Order: IA_CONFLICT_DETECTOR -> IA_PRE_COMMIT_GUARD
    """
    def __init__(self, steps: List[IPipelineStep]):
        super().__init__("PreCommitPipeline", "1.0.0", steps)

class ReviewPipeline(FixedOrderPipeline):
    """
    Pipeline: ReviewPipeline
    Order: IA_REVIEW_SUMMARIZER -> IA_PATTERN_DETECTOR
    """
    def __init__(self, steps: List[IPipelineStep]):
        super().__init__("ReviewPipeline", "1.0.0", steps)
