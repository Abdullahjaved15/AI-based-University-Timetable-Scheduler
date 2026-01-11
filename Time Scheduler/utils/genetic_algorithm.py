import random
import numpy as np
from typing import List, Dict

class GeneticTimetableSolver:
    def __init__(self, courses, rooms, time_slots, faculty, enrollments, population_size=100):
        self.courses = courses
        self.rooms = rooms
        self.time_slots = time_slots
        self.faculty = faculty
        self.enrollments = enrollments
        self.population_size = population_size
        
    def create_chromosome(self):
        """Create a random timetable assignment"""
        chromosome = {}
        for course in self.courses:
            if course.is_active:
                chromosome[course.id] = {
                    'room': random.choice(self.rooms),
                    'time_slot': random.choice(self.time_slots),
                    'faculty': random.choice(self.faculty)
                }
        return chromosome
    
    def fitness(self, chromosome):
        """Calculate fitness score - lower is better"""
        score = 0
        
        # Room capacity violations
        for course_id, assignment in chromosome.items():
            enrolled = len([e for e in self.enrollments if e.course_id == course_id])
            if assignment['room'].capacity < enrolled:
                score += 10
                
        # Student conflicts
        student_conflicts = self.count_student_conflicts(chromosome)
        score += student_conflicts * 5
        
        # Faculty conflicts
        faculty_conflicts = self.count_faculty_conflicts(chromosome)
        score += faculty_conflicts * 3
        
        return score
    
    def count_student_conflicts(self, chromosome):
        conflicts = 0
        student_schedule = {}
        
        for course_id, assignment in chromosome.items():
            time_slot_id = assignment['time_slot'].id
            course_students = [e.student_id for e in self.enrollments if e.course_id == course_id]
            
            for student_id in course_students:
                if student_id not in student_schedule:
                    student_schedule[student_id] = set()
                if time_slot_id in student_schedule[student_id]:
                    conflicts += 1
                student_schedule[student_id].add(time_slot_id)
                
        return conflicts
    
    def count_faculty_conflicts(self, chromosome):
        conflicts = 0
        faculty_schedule = {}
        
        for course_id, assignment in chromosome.items():
            faculty_id = assignment['faculty'].id
            time_slot_id = assignment['time_slot'].id
            
            if faculty_id not in faculty_schedule:
                faculty_schedule[faculty_id] = set()
            if time_slot_id in faculty_schedule[faculty_id]:
                conflicts += 1
            faculty_schedule[faculty_id].add(time_slot_id)
            
        return conflicts
    
    def evolve(self, generations=1000):
        """Evolve population for given generations"""
        population = [self.create_chromosome() for _ in range(self.population_size)]
        
        for generation in range(generations):
            # Evaluate fitness
            fitness_scores = [self.fitness(chromosome) for chromosome in population]
            
            # Selection
            selected = self.tournament_selection(population, fitness_scores)
            
            # Crossover and mutation
            new_population = []
            while len(new_population) < self.population_size:
                parent1, parent2 = random.sample(selected, 2)
                child1, child2 = self.crossover(parent1, parent2)
                child1 = self.mutate(child1)
                child2 = self.mutate(child2)
                new_population.extend([child1, child2])
                
            population = new_population[:self.population_size]
            
            # Check for solution
            best_fitness = min(fitness_scores)
            if best_fitness == 0:  # Perfect solution found
                break
                
        # Return best solution
        fitness_scores = [self.fitness(chromosome) for chromosome in population]
        best_index = np.argmin(fitness_scores)
        return population[best_index]
    
    def tournament_selection(self, population, fitness_scores, tournament_size=3):
        selected = []
        for _ in range(len(population)):
            contestants = random.sample(list(zip(population, fitness_scores)), tournament_size)
            winner = min(contestants, key=lambda x: x[1])[0]
            selected.append(winner)
        return selected
    
    def crossover(self, parent1, parent2):
        """Single-point crossover"""
        course_ids = list(parent1.keys())
        crossover_point = random.randint(1, len(course_ids) - 1)
        
        child1, child2 = {}, {}
        for i, course_id in enumerate(course_ids):
            if i < crossover_point:
                child1[course_id] = parent1[course_id]
                child2[course_id] = parent2[course_id]
            else:
                child1[course_id] = parent2[course_id]
                child2[course_id] = parent1[course_id]
                
        return child1, child2
    
    def mutate(self, chromosome, mutation_rate=0.1):
        """Randomly mutate some genes"""
        for course_id in chromosome:
            if random.random() < mutation_rate:
                chromosome[course_id] = {
                    'room': random.choice(self.rooms),
                    'time_slot': random.choice(self.time_slots),
                    'faculty': random.choice(self.faculty)
                }
        return chromosome