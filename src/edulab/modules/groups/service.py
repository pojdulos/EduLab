from sqlalchemy import select
from .models import Group, Participant

def clean(value, limit, required=True):
    value = value.strip()
    if len(value) > limit or (required and not value):
        raise ValueError("Invalid field length")
    return value

def groups(db):
    return db.scalars(select(Group).order_by(Group.archived, Group.name)).all()

def group(db, group_id):
    obj = db.get(Group, group_id)
    if obj is None:
        raise LookupError("Group not found")
    return obj

def participants(db, group_id):
    return db.scalars(select(Participant).where(Participant.group_id == group_id).order_by(Participant.name)).all()

def save_group(db, name, group_id=None):
    name = clean(name, 200)
    obj = Group(name=name) if group_id is None else group(db, group_id)
    obj.name = name
    db.add(obj)
    db.commit()
    return obj

def save_participant(db, group_id, name, student_number="", participant_id=None):
    if group(db, group_id).archived:
        raise ValueError("Archived group")
    name, student_number = clean(name, 200), clean(student_number, 80, False)
    obj = Participant(group_id=group_id) if participant_id is None else db.get(Participant, participant_id)
    if obj is None or obj.group_id != group_id:
        raise LookupError("Participant not found")
    obj.name, obj.student_number = name, student_number
    db.add(obj)
    db.commit()

def bulk_add(db, group_id, lines):
    if group(db, group_id).archived:
        raise ValueError("Archived group")
    rows = [line.split("\t") for line in lines.splitlines() if line.strip()]
    if len(rows) > 500 or any(len(row) > 2 for row in rows):
        raise ValueError("Use up to 500 lines: name, optional tab and student number")
    objects = [Participant(group_id=group_id, name=clean(row[0], 200),
                           student_number=clean(row[1] if len(row)==2 else "", 80, False)) for row in rows]
    db.add_all(objects)
    db.commit()

def remove_participant(db, group_id, participant_id):
    if group(db, group_id).archived:
        raise ValueError("Archived group")
    obj = db.get(Participant, participant_id)
    if obj is None or obj.group_id != group_id:
        raise LookupError("Participant not found")
    db.delete(obj)
    db.commit()
