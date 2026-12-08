import os
import shutil
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import List

from fastapi import HTTPException
from fastapi_pagination.cursor import CursorPage
from fastapi_pagination.ext.sqlalchemy import paginate
from sqlmodel import and_, select

from ..models.persons import Person
from ..models.simulations import Cluster, Simulation, SimulationStatus
from .utils import create_results_zip

STORAGE_DIR = os.environ.get("CONEXS_STORAGE_DIR")


def get_simulations(session, user_id) -> List[Simulation]:
    statement = select(Simulation).join(Person).where(Person.identifier == user_id)

    results = session.exec(statement)

    return results.all()


def get_simulations_page(session, user_id) -> CursorPage[Simulation]:
    statement = select(Simulation).join(Person).where(Person.identifier == user_id)

    return paginate(session, statement.order_by(Simulation.id.desc()))


def get_simulation(session, id, user_id) -> Simulation:
    statement = (
        select(Simulation)
        .join(Person)
        .where(and_(Person.identifier == user_id, Simulation.id == id))
    )

    simulation = session.exec(statement).first()

    if simulation:
        return simulation
    else:
        raise HTTPException(status_code=404, detail=f"No simulation with id={id}")


def get_simulation_zipped(session, id, user_id) -> BytesIO:
    statement = (
        select(Simulation)
        .join(Person)
        .where(and_(Person.identifier == user_id, Simulation.id == id))
    )

    simulation = session.exec(statement).first()

    if not simulation:
        raise HTTPException(status_code=404, detail=f"No simulation with id={id}")

    wd = get_working_directory(simulation)

    return create_results_zip(wd, simulation.simulation_type_id)


def get_user_directory(identifier):
    return Path(STORAGE_DIR) / Path(identifier)


def get_working_directory(simulation: Simulation):
    if simulation.working_directory is None:
        return None

    return str(
        get_user_directory(simulation.person.identifier)
        / Path(simulation.working_directory)
    )


def get_user_folder(user_id):
    directory = str(get_user_directory(user_id))

    if not os.path.isdir(directory):
        raise HTTPException(status_code=404, detail="Item not found")

    return directory


def write_archive(dir, filepath):
    p = Path(filepath)
    shutil.make_archive(p.parent / p.stem, "zip", dir)


def get_tmp_dir():
    with TemporaryDirectory(dir=STORAGE_DIR) as tmp_dir:
        yield tmp_dir


def request_cancel_simulation(session, id, user_id):
    sim = get_simulation(session, id, user_id)

    if (
        sim.status == SimulationStatus.running
        or sim.status == SimulationStatus.requested
        or sim.status == SimulationStatus.submitted
    ):
        sim.status = SimulationStatus.request_cancel
        session.add(sim)
        session.commit()
        session.refresh(sim)

    return sim


def get_cluster(session):
    statement = select(Cluster)
    results = session.exec(statement)

    return results.first()
