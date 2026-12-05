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

    while (i < len(order) or queue):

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

def metrics(procs, timeline):
    rows = []
    for proc in procs:
        slices = [(start, end) for pid, start, end in timeline if pid == proc.pid]
        completion = slices[-1][1]

        t_sejour = completion - proc.arrival
        t_attente = t_sejour - proc.burst
        t_reponse = slices[0][0] - proc.arrival
        rows.append({
            "pid": proc.pid,
            "completion": completion,
            "sejour": t_sejour,
            "attente": t_attente,
            "reponse": t_reponse,
        })
        # print(f"Process : {proc.pid} Completion time : {completion} T.sejour : {t_sejour} T.attente : {t_attente} T.reponse {t_reponse}")
    return rows

def moyennes(rows):
    n = len(rows)
    attente = sum([a["attente"] for a in rows]) / n
    sejour = sum([s["sejour"] for s in rows]) / n
    reponse = sum([r["reponse"] for r in rows]) / n
    return attente, sejour, reponse


def gantt(timeline):
    haut = "|"
    bas = ""
    for pid, start, end in timeline:
        nom = "--" if pid is None else pid
        haut += f" {nom} |"
        bas += f"{start:<5}"
    bas += str(timeline[-1][2])
    print(haut)
    print(bas)

def report(procs, timeline):
    gantt(timeline)
    print()

    rows = metrics(procs, timeline)
    print(f"{'PID':<6}{'Fin':>6}{'Sejour':>8}{'Attente':>9}{'Reponse':>9}")
    for r in rows:
        print(f"{r['pid']:<6}{r['completion']:>6}{r['sejour']:>8}{r['attente']:>9}{r['reponse']:>9}")

    attente, sejour, reponse = moyennes(rows)
    print(f"Attente moyenne : {attente:.2f}  "
          f"Sejour moyen : {sejour:.2f}  "
          f"Reponse moyenne : {reponse:.2f}")       

if __name__ == "__main__":
    print("=== FCFS ===");      report(procs, fcfs(procs));     print()
    print("=== SJF ===");       report(procs, sjf(procs));      print()
    print("=== PRIORITY ===");  report(procs, priority(procs)); print()
    print("=== RR q=4 ===");    report(procs, round_robin(procs, 4)); print()
