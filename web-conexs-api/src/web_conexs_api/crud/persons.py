from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session, select

from ..models.persons import Person, PersonInput


def get_or_create_person(session: Session, user_id: str):

    p = PersonInput(identifier=user_id)
    person = Person.model_validate(p)

    # try and insert here to remove race condition between creation and select
    # will do nothing if person exists
    statement = insert(Person).values(identifier=user_id).on_conflict_do_nothing()
    session.exec(statement)

    statement = select(Person).where(Person.identifier == user_id)
    person = session.exec(statement).first()

    return person


def get_person(session, person_id):
    statement = select(Person).where(Person.identifier == person_id)
    person = session.exec(statement).first()

    if person is None:
        # auth successful but not in db yet
        person = Person(id=None, identifier=person_id)

    return person
