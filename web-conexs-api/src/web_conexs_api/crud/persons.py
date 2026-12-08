from sqlmodel import Session, select

from ..models.persons import Person, PersonInput


def get_or_create_person(session: Session, user_id: str):
    statement = select(Person).where(Person.identifier == user_id)

    person = session.exec(statement).first()

    if person is None:
        p = PersonInput(identifier=user_id)
        person = Person.model_validate(p)

        session.add(person)
        session.commit()
        session.refresh(person)

    return person


def get_person(session, person_id):
    statement = select(Person).where(Person.identifier == person_id)
    person = session.exec(statement).first()

    if person is None:
        # auth successful but not in db yet
        person = Person(id=None, identifier=person_id, admin=False)

    return person
