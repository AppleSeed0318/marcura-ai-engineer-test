from pydantic import BaseModel, Field


class Clause(BaseModel):
    id: str
    title: str
    text: str


class ClauseList(BaseModel):
    clauses: list[Clause] = Field(default_factory=list)
