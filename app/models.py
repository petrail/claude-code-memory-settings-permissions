"""Pydantic modeli: oblik podataka koje servis prima i vraća."""

from datetime import datetime

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """Podaci koje klijent šalje kada pravi novi zadatak."""

    title: str = Field(min_length=1)
    description: str = ""


class TaskUpdate(BaseModel):
    """Podaci za delimičnu izmenu zadatka; šalju se samo polja koja se menjaju."""

    title: str | None = Field(default=None, min_length=1)
    description: str | None = None
    done: bool | None = None


class Task(BaseModel):
    """Zadatak onako kako ga servis čuva i vraća klijentu."""

    id: int
    title: str
    description: str
    done: bool
    created_at: datetime
