import enum
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel

from .simulations import Simulation, SimulationInputBase


class OrcaCalculation(enum.Enum):
    xas = "xas"
    xes = "xes"
    opt = "opt"
    scf = "scf"


class OrcaSolvent(enum.Enum):
    Water = "Water"
    Acetone = "Acetone"
    Acetonitrile = "Acetonitrile"
    Ammonia = "Ammonia"
    Benzene = "Benzene"
    CCl4 = "CCl4"
    CH2Cl2 = "CH2Cl2"
    Chloroform = "Chloroform"
    Cyclohexane = "Cyclohexane"
    DMF = "DMF"
    DMSO = "DMSO"
    Ethanol = "Ethanol"
    Hexane = "Hexane"
    Methanol = "Methanol"
    Octanol = "Octanol"
    Pyridine = "Pyridine"
    THF = "THF"
    Toluene = "Toluene"


class OrcaFunctional(enum.Enum):
    BP86 = "BP86"
    BLYP = "BLYP"
    B3LYP_RIJCOSX = "B3LYP RIJCOSX"


class OrcaBasisSet(enum.Enum):
    def2_SVP = "def2-SVP"
    def2_SV_P = "def2-SV(P)"
    def2_TZVP = "def2-TZVP"
    x2c_TZVPall = "x2c-TZVPall"


class OrcaSimulationInput(SQLModel):
    functional: OrcaFunctional
    basis_set: OrcaBasisSet
    charge: int
    multiplicity: int
    calculation_type: OrcaCalculation
    solvent: Optional[OrcaSolvent] = None
    orb_win_0_start: Optional[int] = None
    orb_win_0_stop: Optional[int] = None
    orb_win_1_start: Optional[int] = None
    orb_win_1_stop: Optional[int] = None


class OrcaSimulation(OrcaSimulationInput, table=True):
    __tablename__: str = "orca_simulation"
    simulation_id: int = Field(
        foreign_key="simulation.id",
        default=None,
        primary_key=True,
    )

    simulation: Simulation = Relationship(
        sa_relationship_kwargs={
            "lazy": "selectin",
            "foreign_keys": "[OrcaSimulation.simulation_id]",
        }
    )


class OrcaSpectrum(enum.Enum):
    abs = "abs"
    absq = "absq"
    xes = "xes"
    xesq = "xesq"


class OrcaCubeInfo(SQLModel):
    index: int
    energy: float
    intensity: float


class OrcaCoreElectrons(SQLModel):
    index: List[int]
    energy: List[float]
    percent: List[float]
    orbital: List[str]


class OrcaCoreOrbitalInfo(SQLModel):
    element: str
    index: int
    electrons: OrcaCoreElectrons


class OrcaSpectrumInput(SQLModel):
    simulation_id: int
    spectrum_type: OrcaSpectrum
    start: int
    stop: int
    broadening: float


class OrcaSpectrum(OrcaSpectrumInput, table=True):
    __tablename__: str = "orca_simulation_spectrum"
    id: int | None = Field(primary_key=True, default=None)


class OrcaSimulationResponse(OrcaSimulationInput):
    simulation: Simulation


class ORCASimulationSubmission(SQLModel):
    orca_input: OrcaSimulationInput
    simulation_input: SimulationInputBase


class OrcaSimulationSubmission(OrcaSimulationInput, SimulationInputBase):
    pass
