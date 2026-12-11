import datetime
import fnmatch
import os
import zipfile
from io import BytesIO

from ..models.simulations import Simulation

smtp_files = "*.out, *.txt, job*, orca_result*, *_conv.txt, xanes.*, result.*"

CONEXS_N_CORES = int(os.environ.get("CONEXS_N_CORES", "16"))
CONEXS_MEMORY = int(os.environ.get("CONEXS_MEMORY", "49152"))


def create_simulation_model(person_id, type_id, chemical_structure_id):
    smodel = {
        "person_id": person_id,
        "simulation_type_id": type_id,
        "request_date": datetime.datetime.now(datetime.timezone.utc),
        "chemical_structure_id": chemical_structure_id,
        "n_cores": CONEXS_N_CORES,
        "memory": CONEXS_MEMORY,
    }

    simulation = Simulation.model_validate(smodel)
    return simulation


def create_results_zip(working_directory: str, simulation_type_id: int) -> BytesIO:
    if not os.path.isdir(working_directory):
        raise RuntimeError(f"Working directory {working_directory} does not exist")

    if simulation_type_id == 1:
        # orca
        include_files = [
            "orca_result*",
            "job.inp",
            "*.out",
            "*.xyz",
            "*.gz",
            "*.json",
        ]
    elif simulation_type_id == 2:
        # fdmnes
        include_files = ["*.txt", "*.out"]
    elif simulation_type_id == 3:
        # qe
        include_files = ["*.UPF", "*.wfc", "*.inp", "*.pwo", "*.dat", "CRASH", "*.out"]
    else:
        raise RuntimeError("Simulation type id not recognised")

    zip_buffer = BytesIO()
    with zipfile.ZipFile(
        file=zip_buffer,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
    ) as zip_archive:
        for file in os.listdir(working_directory):
            for wildcard in include_files:
                if fnmatch.fnmatch(file, wildcard):
                    zip_archive.write(
                        os.path.join(working_directory, file), arcname=file
                    )
                    continue

    zip_buffer.seek(0)

    return zip_buffer
