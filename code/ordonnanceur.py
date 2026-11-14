import json
from dataclasses import dataclass

path = "data/processes.json"

# Part 1 : Loading the processes
@dataclass
class Process:
    pid : str
    arrival : int
    burst : int
    priority : int    


def load_processes(path):
    with open(path, "r", encoding="utf-8") as file:
        return [Process(**item) for item in json.load(file)]
procs = load_processes(path) 


# Part 2 : setting up the processes for sorting

def _non_preemptive(procs, key): # loads processes by choice rule
    todo = sorted(procs, key=lambda checkproc: checkproc.arrival) # all proceses sorted by arrival
    t = 0
    timeline = []

    while (todo != []):
        ready = [proc for proc in todo if proc.arrival<=t] # creates a list of processes that are ready to run
        chosen = min(ready, key=key) # returns one process
        timeline.append((chosen.pid, t, t + chosen.burst))
        t += chosen.burst
        todo.remove(chosen)

    
    return timeline
print("This prints : ", _non_preemptive(procs, lambda checkproc: checkproc.arrival))

