import enum

from sqlmodel import Field, Relationship, SQLModel

from .simulations import Simulation, SimulationInputBase


class ConductivityType(enum.Enum):
    metallic = "metallic"
    semiconductor = "semiconductor"
    insulator = "insulator"


class QEEdge(enum.Enum):
    k = "k"
    l2 = "l2"
    l3 = "l3"
    l23 = "l23"


class QESimulationInput(SQLModel):
    absorbing_atom: int
    edge: QEEdge
    conductivity: ConductivityType


class QESimulation(QESimulationInput, table=True):
    __tablename__: str = "qe_simulation"
    simulation_id: int = Field(
        foreign_key="simulation.id",
        default=None,
        primary_key=True,
    )

    simulation: Simulation = Relationship(
        sa_relationship_kwargs={
            "lazy": "selectin",
            "foreign_keys": "[QESimulation.simulation_id]",
        }
    )


class QESimulationResponse(QESimulationInput):
    simulation: Simulation


class QESimulationSubmission(QESimulationInput, SimulationInputBase):
    pass
