import enum

from sqlmodel import Field, Relationship, SQLModel

from .simulations import Simulation, SimulationInputBase


class Edge(enum.Enum):
    k = "k"
    l1 = "l1"
    l2 = "l2"
    l3 = "l3"
    m1 = "m1"
    m2 = "m2"
    m3 = "m3"
    m4 = "m4"
    m5 = "m5"


class FdmnesSimulationInput(SQLModel):
    element: int
    edge: Edge
    greens_approach: bool


class FdmnesSimulation(FdmnesSimulationInput, table=True):
    __tablename__: str = "fdmnes_simulation"
    simulation_id: int = Field(
        foreign_key="simulation.id",
        default=None,
        primary_key=True,
    )

    simulation: Simulation = Relationship(
        sa_relationship_kwargs={
            "lazy": "selectin",
            "foreign_keys": "[FdmnesSimulation.simulation_id]",
        }
    )


class FdmnesSimulationResponse(FdmnesSimulationInput):
    simulation: Simulation


class FDMNESSimulationSubmission(FdmnesSimulationInput, SimulationInputBase):
    pass
