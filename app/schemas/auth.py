from pydantic import BaseModel, ConfigDict, Field, field_validator


class Credenciais(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    senha: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def email_valido(cls, valor: str) -> str:
        valor = valor.strip().lower()
        nome, _, dominio = valor.partition("@")
        if not nome or "." not in dominio:
            raise ValueError("e-mail inválido")
        return valor


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
