from pydantic import BaseModel, ConfigDict, Field


class FundoCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=100)


class FundoResponse(FundoCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
