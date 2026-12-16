from fastapi import APIRouter, Depends
from sqlmodel import Session

from ..auth import get_current_user
from ..crud.persons import get_person
from ..database import get_session

router = APIRouter()


@router.get("/")
def check(
    session: Session = Depends(get_session), user_id: str = Depends(get_current_user)
):
    return get_person(session, user_id)
