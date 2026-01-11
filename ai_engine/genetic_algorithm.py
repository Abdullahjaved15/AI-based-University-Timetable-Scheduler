from typing import List, Dict, Any
import random
import copy


def improve_with_ga(timetable: List[Dict[str, Any]], 
                    population_size: int = 50,
                    generations: int = 100,
                    mutation_rate: float = 0.1,
                    crossover_rate: float = 0.7) -> List[Dict[str, Any]]:
    """Improve a timetable using a Genetic Algorithm.

    This function:
    - Encode timetable as chromosomes
    - Define fitness based on soft constraints (preferences, room utilization, etc.)
    - Run selection, crossover, mutation
    """
    
    if not timetable or len(timetable) < 2:
        return timetable
    
    # Initialize population
    population = _initialize_population(timetable, population_size)
    
    # Evolve population
    for generation in range(generations):
        # Evaluate fitness
        fitness_scores = [_calculate_fitness(individual) for individual in population]
        
        # Select parents
        parents = _tournament_selection(population, fitness_scores, population_size // 2)
        
        # Create new generation
        new_population = []
        
        # Elitism - keep best individual
        best_idx = fitness_scores.index(max(fitness_scores))
        new_population.append(copy.deepcopy(population[best_idx]))
        
        # Generate offspring
        while len(new_population) < population_size:
            if random.random() < crossover_rate and len(parents) >= 2:
                parent1, parent2 = random.sample(parents, 2)
                offspring1, offspring2 = _crossover(parent1, parent2)
                new_population.append(offspring1)
                if len(new_population) < population_size:
                    new_population.append(offspring2)
            else:
                # Clone a parent
                new_population.append(copy.deepcopy(random.choice(parents)))
        
        # Mutate
        for i in range(1, len(new_population)):  # Skip elite
            if random.random() < mutation_rate:
                new_population[i] = _mutate(new_population[i])
        
        population = new_population
    
    # Return best individual
    fitness_scores = [_calculate_fitness(individual) for individual in population]
    best_idx = fitness_scores.index(max(fitness_scores))
    return population[best_idx]


def _initialize_population(timetable: List[Dict[str, Any]], size: int) -> List[List[Dict[str, Any]]]:
    """Initialize population with variations of the timetable."""
    population = [copy.deepcopy(timetable)]  # Include original
    
    # Create variations by swapping time slots
    for _ in range(size - 1):
        individual = copy.deepcopy(timetable)
        
        # Randomly swap some time slots
        if len(individual) > 1:
            for _ in range(min(5, len(individual) // 2)):
                idx1, idx2 = random.sample(range(len(individual)), 2)
                # Swap day and time
                individual[idx1]["day_of_week"], individual[idx2]["day_of_week"] = \
                    individual[idx2]["day_of_week"], individual[idx1]["day_of_week"]
                individual[idx1]["start_time"], individual[idx2]["start_time"] = \
                    individual[idx2]["start_time"], individual[idx1]["start_time"]
                individual[idx1]["end_time"], individual[idx2]["end_time"] = \
                    individual[idx2]["end_time"], individual[idx1]["end_time"]
        
        population.append(individual)
    
    return population


def _calculate_fitness(individual: List[Dict[str, Any]]) -> float:
    """Calculate fitness score for a timetable.
    
    Higher score = better timetable.
    Considers:
    - Teacher preferences
    - Room utilization
    - Balanced distribution
    - Consecutive classes
    """
    if not individual:
        return 0.0
    
    score = 100.0  # Start with base score
    
    # Penalize conflicts (should be handled by CSP, but check anyway)
    conflicts = _count_conflicts(individual)
    score -= conflicts * 50.0  # Heavy penalty for conflicts
    
    # Reward balanced teacher workload
    teacher_loads = {}
    for entry in individual:
        teacher_id = entry.get("teacher_id")
        teacher_loads[teacher_id] = teacher_loads.get(teacher_id, 0) + 1
    
    # Calculate variance in teacher loads (lower is better)
    if teacher_loads:
        loads = list(teacher_loads.values())
        avg_load = sum(loads) / len(loads)
        variance = sum((l - avg_load) ** 2 for l in loads) / len(loads)
        score -= variance * 2.0  # Penalize high variance
    
    # Reward consecutive classes in same building (simplified)
    # This would require room building info
    
    # Reward balanced day distribution
    day_distribution = {}
    for entry in individual:
        day = entry.get("day_of_week")
        day_distribution[day] = day_distribution.get(day, 0) + 1
    
    if day_distribution:
        counts = list(day_distribution.values())
        avg_count = sum(counts) / len(counts)
        variance = sum((c - avg_count) ** 2 for c in counts) / len(counts)
        score -= variance * 1.0  # Penalize uneven distribution
    
    return max(0.0, score)  # Ensure non-negative


def _count_conflicts(individual: List[Dict[str, Any]]) -> int:
    """Count number of conflicts in timetable."""
    conflicts = 0
    
    # Check teacher conflicts
    teacher_schedule = {}
    for entry in individual:
        key = (entry.get("teacher_id"), entry.get("day_of_week"), entry.get("start_time"))
        if key in teacher_schedule:
            conflicts += 1
        teacher_schedule[key] = True
    
    # Check room conflicts
    room_schedule = {}
    for entry in individual:
        key = (entry.get("room_id"), entry.get("day_of_week"), entry.get("start_time"))
        if key in room_schedule:
            conflicts += 1
        room_schedule[key] = True
    
    # Check section conflicts
    section_schedule = {}
    for entry in individual:
        key = (entry.get("section_id"), entry.get("day_of_week"), entry.get("start_time"))
        if key in section_schedule:
            conflicts += 1
        section_schedule[key] = True
    
    return conflicts


def _tournament_selection(population: List[List[Dict[str, Any]]],
                         fitness_scores: List[float],
                         num_parents: int,
                         tournament_size: int = 3) -> List[List[Dict[str, Any]]]:
    """Select parents using tournament selection."""
    parents = []
    
    for _ in range(num_parents):
        tournament = random.sample(list(zip(population, fitness_scores)), tournament_size)
        winner = max(tournament, key=lambda x: x[1])
        parents.append(winner[0])
    
    return parents


def _crossover(parent1: List[Dict[str, Any]],
              parent2: List[Dict[str, Any]]) -> tuple:
    """Perform crossover between two parents."""
    if len(parent1) != len(parent2) or len(parent1) < 2:
        return parent1, parent2
    
    # Single-point crossover
    crossover_point = random.randint(1, len(parent1) - 1)
    
    offspring1 = parent1[:crossover_point] + parent2[crossover_point:]
    offspring2 = parent2[:crossover_point] + parent1[crossover_point:]
    
    return offspring1, offspring2


def _mutate(individual: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Mutate an individual by randomly changing time slots."""
    if not individual:
        return individual
    
    mutated = copy.deepcopy(individual)
    
    # Randomly swap time slots for a few entries
    num_mutations = max(1, len(mutated) // 10)
    
    days = ["MON", "TUE", "WED", "THU", "FRI"]
    time_slots = [
        ("08:30:00", "09:55:00"),
        ("09:55:00", "11:20:00"),
        ("11:20:00", "12:45:00"),
        ("13:40:00", "15:05:00"),
        ("15:05:00", "16:30:00"),
    ]
    
    for _ in range(num_mutations):
        if len(mutated) > 0:
            idx = random.randint(0, len(mutated) - 1)
            mutated[idx]["day_of_week"] = random.choice(days)
            start, end = random.choice(time_slots)
            mutated[idx]["start_time"] = start
            mutated[idx]["end_time"] = end
    
    return mutated
