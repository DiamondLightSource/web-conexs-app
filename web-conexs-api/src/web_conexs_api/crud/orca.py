import json
import os

import numpy as np
from fastapi import HTTPException
from sqlmodel import Session, and_, select

from ..jobfilebuilders import build_orca_input_file
from ..models.orca import OrcaCalculation, OrcaSimulation, OrcaSimulationSubmission
from ..models.persons import Person
from ..models.simulations import Simulation
from .persons import get_or_create_person
from .simulations import get_working_directory
from .structures import get_molecular_structure
from .utils import create_simulation_model

RESULT = "/orca_result.txt"
CUBE = "/cube.json"
ORBITALS = "/orbitals.json"
XYZ = "/job.xyz"


def get_orca_simulation(session, id, user_id) -> OrcaSimulation:
    statement = (
        select(OrcaSimulation)
        .join(Simulation)
        .join(Person)
        .where(and_(Person.identifier == user_id, OrcaSimulation.simulation_id == id))
    )

    simulation = session.exec(statement).first()

    if simulation:
        return simulation
    else:
        raise HTTPException(status_code=404, detail=f"No simulation with id={id}")


def submit_orca_simulation(
    orca_input: OrcaSimulationSubmission, session: Session, user_id
) -> OrcaSimulation:
    person = get_or_create_person(session, user_id)

    if not person.accepted_orca_eula:
        raise HTTPException(
            status_code=403, detail="User has not accepted the Orca EULA"
        )

    simulation = create_simulation_model(
        person.id, 1, orca_input.chemical_structure_id, session
    )

    orca = OrcaSimulation.model_validate(orca_input)
    orca.simulation = simulation

    session.add(orca)
    session.commit()
    session.refresh(orca)

    return orca


def get_orca_jobfile(session, id, user_id):
    orca_simulation = get_orca_simulation(session, id, user_id)
    structure = get_molecular_structure(
        session, orca_simulation.simulation.chemical_structure_id, user_id
    )

    return build_orca_input_file(orca_simulation, structure)


def get_orca_output(session, id, user_id):
    orca_simulation = get_orca_simulation(session, id, user_id)

    wd = get_working_directory(orca_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + RESULT

    with open(result_file) as fh:
        file = fh.read()

        return file


def get_orca_cube_info(session, id, user_id):
    orca_simulation = get_orca_simulation(session, id, user_id)

    wd = get_working_directory(orca_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + CUBE

    if not os.path.isfile(result_file):
        raise HTTPException(status_code=404, detail="Item not found")

    with open(result_file) as fh:
        info = json.load(fh)

        return info


def get_orca_population_info(session, id, user_id):
    orca_simulation = get_orca_simulation(session, id, user_id)

    wd = get_working_directory(orca_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + ORBITALS

    if not os.path.isfile(result_file):
        raise HTTPException(status_code=404, detail="Item not found")

    with open(result_file) as fh:
        info = json.load(fh)

        return info


def get_orca_cube_file(session, id, cube_id, user_id):
    orca_simulation = get_orca_simulation(session, id, user_id)

    wd = get_working_directory(orca_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + f"/job.cisdp{cube_id:02}.cube.gz"

    if not os.path.isfile(result_file):
        raise HTTPException(status_code=404, detail="Item not found")

    with open(result_file, "rb") as fh:
        file = fh.read()

        return file


def get_orca_xyz(session, id, user_id):
    orca_simulation = get_orca_simulation(session, id, user_id)

    wd = get_working_directory(orca_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + XYZ

    with open(result_file) as fh:
        file = fh.read()

        return file


def get_orca_xas(session, id, user_id):
    orca_simulation = get_orca_simulation(session, id, user_id)

    wd = get_working_directory(orca_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    kwd = "0.ABSQ" if orca_simulation.calculation_type == OrcaCalculation.xas else "XES"

    result_file = wd + f"/orca_result.txt.{kwd}.dat"

    result_stk = wd + f"/orca_result.txt.{kwd}.stk"

    if not os.path.isfile(result_file):
        raise HTTPException(status_code=404, detail="Item not found")

    out = np.loadtxt(result_file)
    out_stk = np.loadtxt(result_stk)

    # Make stk into plottable "sticks"
    stk_energy = np.zeros_like(out_stk[:, 0], shape=[out_stk[:, 0].shape[0] * 3])
    stk_energy[0::3] = out_stk[:, 0]
    stk_energy[1::3] = out_stk[:, 0]
    stk_energy[2::3] = out_stk[:, 0]

    stk_xas = np.zeros_like(out_stk[:, 0], shape=[out_stk[:, 0].shape[0] * 3])
    stk_xas[1::3] = out_stk[:, 1]

    output = {
        "energy": out[:, 0].tolist(),
        "xas": out[:, 1].tolist(),
        "stk_energy": stk_energy.tolist(),
        "stk_xas": stk_xas.tolist(),
    }

    return output
