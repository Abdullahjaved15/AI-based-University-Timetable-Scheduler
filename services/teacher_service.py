from typing import List

from models.academic import Teacher


def get_available_teachers() -> List[Teacher]:
    # TODO: filter by workload, availability, etc.
    return Teacher.query.all()
