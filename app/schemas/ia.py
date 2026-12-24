from pydantic import BaseModel, Field


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=3, max_length=1000)
