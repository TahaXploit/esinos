import json
from dataclasses import dataclass
from collections import deque

path = "data/test.json"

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
        if (ready == []): # In case no process is live
            next_arrival = min([checkproc.arrival for checkproc in todo]) # Calculates next arrival to determine the end of idle
            idle = (None, t, next_arrival) # A tuple used as idle to represent an empty process
            timeline.append(idle) # We append the tuple accordingly to fill in the empty next arrival
            t = next_arrival # we append the timer to contain the new time
            continue 
        
        chosen = min(ready, key=key) # returns one process
        live_proc = chosen.pid
        current_time = t
        finish_time = t + chosen.burst
        timeline.append((live_proc, current_time, finish_time))
        t += chosen.burst
        todo.remove(chosen)
        # print(f"Current process : {live_proc}, starting time : {current_time}, finish time : {finish_time}.") # See live processing
    
    return timeline

# Part 3 : Sorting the processes

def fcfs(procs):
    return _non_preemptive(procs, lambda checkproc: checkproc.arrival)

def sjf(procs):
    return _non_preemptive(procs, lambda checkproc: checkproc.burst)

def priority(procs):
    return _non_preemptive(procs, lambda checkproc: checkproc.priority)

def round_robin(procs, quantum):
    order = sorted(procs, key=lambda checkproc: checkproc.arrival)
    remaining = {checkproc.pid : checkproc.burst for checkproc in procs}
    queue = deque()
    t = 0
    timeline = []
    i = 0

    while (i < len (order) or queue):

        while (i < len(order) and order[i].arrival <= t):
            queue.append(order[i])
            i += 1

        if not queue:
            next_arrival = order[i].arrival
            timeline.append((None, t, next_arrival))
            t = next_arrival
            continue
        
            
        tete = queue.popleft()
        tete_time = min(quantum, remaining[tete.pid])
        timeline.append((tete.pid, t, t + tete_time))
        t += tete_time
        remaining[tete.pid] -= tete_time

        while (i < len(order) and order[i].arrival <= t):
            queue.append(order[i])
            i += 1

        if remaining[tete.pid] > 0:
            queue.append(tete)
    
        # print("Timeline : ",timeline, "Remaining : ", remaining)
        # print([proc.pid for proc in queue], i)
    return timeline


print("FCFS : ", fcfs(procs))
print("SJF : ", sjf(procs))
print("PRIORITY : ", priority(procs))
print("RR qntm of 2 : ", round_robin(procs, 2))
