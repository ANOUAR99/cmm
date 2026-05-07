from pydantic import BaseModel
from typing import Dict


class ParameterDetails(BaseModel):
    type: str


class FunctionDefinition(BaseModel):
    name: str
    description: str
    parameters: Dict[str, ParameterDetails]
    returns: ParameterDetails


class PromptInput(BaseModel):
    prompt: str
