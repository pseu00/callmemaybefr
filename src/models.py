from typing import Dict

from pydantic import BaseModel, Field


class ParameterDef(BaseModel):
    type: str


class ReturnDef(BaseModel):
    type: str


class FunctionDef(BaseModel):
    name: str
    description: str
    parameters: Dict[str, ParameterDef] = Field(default_factory=dict)
    returns: ReturnDef


class PromptTest(BaseModel):
    prompt: str
