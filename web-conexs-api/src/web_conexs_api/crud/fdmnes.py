import os

import numpy as np
from fastapi import HTTPException
from sqlmodel import Session, and_, select

from ..jobfilebuilders import build_fdmnes_inputfile, fdmnes_molecule_to_crystal
from ..models.fdmnes import FdmnesSimulation, FDMNESSimulationSubmission
from ..models.persons import Person
from ..models.simulations import Simulation
from .persons import get_or_create_person
from .simulations import get_working_directory
from .structures import get_structure
from .utils import create_simulation_model

RESULT = "/result_conv.txt"
AXIS = "energy"
XAS = "xas"


def submit_fdmnes_simulation(
    fdmnes_input: FDMNESSimulationSubmission, session: Session, user_id: str
) -> FdmnesSimulation:
    person = get_or_create_person(session, user_id)

    simulation = create_simulation_model(
        person.id, 2, fdmnes_input.chemical_structure_id, session
    )

    fdmnes = FdmnesSimulation.model_validate(fdmnes_input)
    fdmnes.simulation = simulation

    session.add(fdmnes)
    session.commit()
    session.refresh(fdmnes)

    return fdmnes


def get_fdmnes_simulation(session, id, user_id) -> FdmnesSimulation:
    statement = (
        select(FdmnesSimulation)
        .join(Simulation)
        .join(Person)
        .where(and_(Person.identifier == user_id, FdmnesSimulation.simulation_id == id))
    )

    simulation = session.exec(statement).first()

    if simulation:
        return simulation
    else:
        raise HTTPException(status_code=404, detail=f"No simulation with id={id}")


def get_fdmnes_jobfile(session, id, user_id):
    fdmnes_simulation = get_fdmnes_simulation(session, id, user_id)

    structure = get_structure(
        session, fdmnes_simulation.simulation.chemical_structure_id, user_id
    )

    # FDMNES supports both crystals and molecules so check structure type here
    if structure.lattice is not None:
        crystalIsMolecule = False
    else:
        structure = fdmnes_molecule_to_crystal(structure)
        crystalIsMolecule = True

    return build_fdmnes_inputfile(fdmnes_simulation, structure, crystalIsMolecule)


def get_fdmnes_output(session, id, user_id):
    fdmnes_simulation = get_fdmnes_simulation(session, id, user_id)

    wd = get_working_directory(fdmnes_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + RESULT

    with open(result_file) as fh:
        file = fh.read()

        return file


def get_fdmnes_xas(session, id, user_id):
    fdmnes_simulation = get_fdmnes_simulation(session, id, user_id)

    wd = get_working_directory(fdmnes_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + RESULT

    if not os.path.isfile(result_file):
        raise HTTPException(status_code=404, detail="Item not found")

    out = np.loadtxt(result_file, skiprows=1)

    output = {AXIS: out[:, 0].tolist(), XAS: out[:, 1].tolist()}

    return output
