from fastapi import APIRouter, Depends
from sqlmodel import Session

from ..auth import get_current_user
from ..crud.simulations import get_cluster
from ..database import get_session
from ..models.simulations import Cluster

router = APIRouter()


@router.get("/status")
def get_cluster_status_endpoint(
    session: Session = Depends(get_session),
    user_id: str = Depends(get_current_user),
) -> Cluster:
    return get_cluster(session)
