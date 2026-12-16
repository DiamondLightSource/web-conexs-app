from sqlmodel import Field, SQLModel


class PersonInput(SQLModel):
    identifier: str = Field(index=True, unique=True)
    accepted_orca_eula: bool = False


class Person(PersonInput, table=True):
    __tablename__: str = "person"
    id: int | None = Field(primary_key=True, default=None)
