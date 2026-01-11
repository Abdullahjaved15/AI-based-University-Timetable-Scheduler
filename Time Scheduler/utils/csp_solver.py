class CSPTimetableSolver:
    def __init__(self, courses, rooms, time_slots, faculty, enrollments):
        self.courses = courses
        self.rooms = rooms
        self.time_slots = time_slots
        self.faculty = faculty
        self.enrollments = enrollments
        self.solution = {}
        
    def is_valid_assignment(self, course, room, time_slot, faculty):
        """Check if assignment violates any constraints"""
        
        # Check room capacity
        enrolled_students = len([e for e in self.enrollments if e.course_id == course.id])
        if room.capacity < enrolled_students:
            return False
            
        # Check faculty availability
        faculty_schedules = [s for s in faculty.schedules if s.time_slot_id == time_slot.id]
        if faculty_schedules:
            return False
            
        # Check room availability
        room_schedules = [s for s in room.schedules if s.time_slot_id == time_slot.id]
        if room_schedules:
            return False
            
        # Check student conflicts
        course_students = [e.student_id for e in self.enrollments if e.course_id == course.id]
        for student_id in course_students:
            student_enrollments = [e for e in self.enrollments if e.student_id == student_id]
            for enrollment in student_enrollments:
                if enrollment.course_id in self.solution:
                    assigned_slot = self.solution[enrollment.course_id]['time_slot']
                    if assigned_slot.id == time_slot.id:
                        return False
                        
        return True
    
    def solve(self):
        """Solve timetable using backtracking with forward checking"""
        courses_to_schedule = [c for c in self.courses if c.is_active]
        return self._backtrack(courses_to_schedule)
    
    def _backtrack(self, remaining_courses):
        if not remaining_courses:
            return True
            
        course = remaining_courses[0]
        
        for room in self.rooms:
            for time_slot in self.time_slots:
                for faculty_member in self.faculty:
                    if self.is_valid_assignment(course, room, time_slot, faculty_member):
                        # Make assignment
                        self.solution[course.id] = {
                            'room': room,
                            'time_slot': time_slot,
                            'faculty': faculty_member
                        }
                        
                        # Recursively assign remaining courses
                        if self._backtrack(remaining_courses[1:]):
                            return True
                            
                        # Backtrack
                        del self.solution[course.id]
                        
        return False
    
    def get_solution(self):
        return self.solution