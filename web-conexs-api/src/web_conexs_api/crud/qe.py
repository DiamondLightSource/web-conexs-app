import os

import numpy as np
from fastapi import HTTPException
from sqlmodel import Session, and_, select

from ..jobfilebuilders import build_qe_inputfile
from ..models.persons import Person
from ..models.qe import QESimulation, QESimulationSubmission
from ..models.simulations import Simulation
from .persons import get_or_create_person
from .simulations import get_working_directory
from .structures import get_crystal_structure
from .utils import create_simulation_model

RESULT = "/result.pwo"
XANES = "/xanes.dat"


def submit_qe_simulation(
    qe_input: QESimulationSubmission, session: Session, user_id: str
) -> QESimulation:
    person = get_or_create_person(session, user_id)

    simulation = create_simulation_model(
        person.id, 3, qe_input.chemical_structure_id, session
    )

    qe = QESimulation.model_validate(qe_input)
    qe.simulation = simulation

    session.add(qe)
    session.commit()
    session.refresh(qe)

    return qe


def get_qe_simulation(session, id, user_id) -> QESimulation:
    statement = (
        select(QESimulation)
        .join(Simulation)
        .join(Person)
        .where(and_(Person.identifier == user_id, QESimulation.simulation_id == id))
    )

    simulation = session.exec(statement).first()

    if simulation:
        return simulation
    else:
        raise HTTPException(status_code=404, detail=f"No simulation with id={id}")


def get_qe_jobfile(session, id, user_id):
    qe_simulation = get_qe_simulation(session, id, user_id)
    structure = get_crystal_structure(
        session, qe_simulation.simulation.chemical_structure_id, user_id
    )

    return build_qe_inputfile(qe_simulation, structure)


def get_qe_output(session, id, user_id):
    qe_simulation = get_qe_simulation(session, id, user_id)

    wd = get_working_directory(qe_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + RESULT

    with open(result_file) as fh:
        file = fh.read()

        return file


def get_qe_xas(session, id, user_id):
    qe_simulation = get_qe_simulation(session, id, user_id)

    wd = get_working_directory(qe_simulation.simulation)

    if wd is None:
        raise HTTPException(status_code=404, detail="Item not found")

    result_file = wd + XANES

    if not os.path.isfile(result_file):
        raise HTTPException(status_code=404, detail="Item not found")

    out = np.loadtxt(result_file)

    output = {"energy": out[:, 0].tolist(), "xas": out[:, 1].tolist()}

    return output
