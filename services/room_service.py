from typing import List

from models.university import Room


def get_available_rooms() -> List[Room]:
    # TODO: filter by capacity, type, availability
    return Room.query.all()
