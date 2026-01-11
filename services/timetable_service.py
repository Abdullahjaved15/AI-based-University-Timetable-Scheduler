from typing import Dict, Any, List

from extensions import db
from models.academic import Batch, Section
from models.schedule import TimetableEntry
from ai_engine.csp_solver import build_initial_csp_solution
from ai_engine.genetic_algorithm import improve_with_ga
from ai_engine.optimizer import optimize_with_lp
from ai_engine.conflict_detector import detect_conflicts


def generate_timetable_for_batch(batch_id: int) -> Dict[str, Any]:
    """Generate a timetable for a given batch (all its sections).

    This wires CSP + GA + LP + conflict detection in phases.
    """

    batch = Batch.query.get(batch_id)
    if not batch:
        return {"status": "error", "message": "Batch not found"}

    # Phase 1: CSP for initial feasible solution (hard constraints only)
    timetable = build_initial_csp_solution(batch)

    # Phase 2: soft-constraint optimization
    timetable = improve_with_ga(timetable)
    timetable = optimize_with_lp(timetable)

    # Phase 3: detect remaining conflicts
    conflicts = detect_conflicts(timetable)

    # Calculate optimization score
    score = _calculate_optimization_score(timetable, conflicts)

    # Persist to DB - first clear existing entries for this batch's sections
    sections = Section.query.filter_by(batch_id=batch.id).all()
    section_ids = [s.id for s in sections]
    
    # Delete existing entries for these sections
    TimetableEntry.query.filter(TimetableEntry.section_id.in_(section_ids)).delete()
    db.session.commit()

    # Add new entries
    for cls in timetable:
        from datetime import datetime
        start_time = datetime.strptime(cls["start_time"], "%H:%M:%S").time()
        end_time = datetime.strptime(cls["end_time"], "%H:%M:%S").time()
        
        entry = TimetableEntry(
            section_id=cls["section_id"],
            course_id=cls["course_id"],
            teacher_id=cls["teacher_id"],
            room_id=cls["room_id"],
            day_of_week=cls["day_of_week"],
            start_time=start_time,
            end_time=end_time,
            is_lab=cls.get("is_lab", False),
        )
        db.session.add(entry)

    db.session.commit()

    return {
        "status": "ok",
        "conflicts": conflicts,
        "count": len(timetable),
        "score": score,
        "timetable": timetable[:10]  # Return first 10 entries for preview
    }


def _calculate_optimization_score(timetable: List[Dict[str, Any]], conflicts: List[Dict[str, Any]]) -> int:
    """Calculate optimization score (0-100)."""
    if not timetable:
        return 0
    
    base_score = 100
    
    # Penalize conflicts
    conflict_penalty = len(conflicts) * 10
    base_score -= conflict_penalty
    
    # Reward balanced distribution
    teacher_loads = {}
    for entry in timetable:
        teacher_id = entry.get("teacher_id")
        teacher_loads[teacher_id] = teacher_loads.get(teacher_id, 0) + 1
    
    if teacher_loads:
        loads = list(teacher_loads.values())
        if len(loads) > 1:
            variance = sum((l - sum(loads)/len(loads)) ** 2 for l in loads) / len(loads)
            base_score -= min(variance * 2, 20)  # Max 20 point penalty
    
    return max(0, min(100, base_score))
