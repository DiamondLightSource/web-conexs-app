import datetime
import enum
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel

from .persons import Person
from .structures import ChemicalStructure, ChemicalStructureResponse


class SimulationType(SQLModel, table=True):
    __tablename__: str = "simulation_type"
    id: int = Field(primary_key=True)
    type: str


class SimulationStatus(enum.Enum):
    requested = "requested"
    submitted = "submitted"
    running = "running"
    completed = "completed"
    failed = "failed"
    error = "error"
    request_cancel = "request_cancel"
    cancelled = "cancelled"
    deleted = "deleted"


class SimulationInputBase(SQLModel):
    chemical_structure_id: int


class SimulationBase(SQLModel):
    person_id: Optional[int] = Field(foreign_key="person.id", default=None)
    working_directory: Optional[str] = None
    simulation_type_id: Optional[int] = Field(
        foreign_key="simulation_type.id", default=None
    )
    chemical_structure_id: Optional[int] = Field(
        foreign_key="chemical_structure.id", default=None
    )

    message: Optional[str] = None
    job_id: Optional[int] = None
    request_date: Optional[datetime.datetime]
    submission_date: Optional[datetime.datetime] = None
    completion_date: Optional[datetime.datetime] = None


class Simulation(SimulationBase, table=True):
    __tablename__: str = "simulation"
    id: int | None = Field(primary_key=True, default=None)
    simulation_type: SimulationType = Relationship(
        sa_relationship_kwargs={
            "lazy": "selectin",
            "foreign_keys": "[Simulation.simulation_type_id]",
        }
    )

    person: Person = Relationship(
        sa_relationship_kwargs={
            "lazy": "selectin",
            "foreign_keys": "[Simulation.person_id]",
        }
    )

    chemical_structure: ChemicalStructure = Relationship(
        sa_relationship_kwargs={
            "lazy": "selectin",
            "foreign_keys": "[Simulation.chemical_structure_id]",
        }
    )

    status: SimulationStatus = SimulationStatus.requested


class SimulationResponse(SimulationBase):
    id: int
    simulation_type: SimulationType
    status: SimulationStatus
    request_date: Optional[datetime.datetime]
    person: Person
    chemical_structure: ChemicalStructureResponse


class Cluster(SQLModel, table=True):
    __tablename__: str = "cluster"
    id: int = Field(
        primary_key=True,
    )
    updated: Optional[datetime.datetime]
