import json
from dataclasses import dataclass

path = "data/processes.json"

@dataclass
class Process:
    pid : str
    arrival : int
    burst : int
    priority : int    


def load_processes(path):
    with open(path, 'r', encoding='utf-8') as file:
        # content = json.load(file)
        # process_list = []
        # for process in content:
            # process_list.append(Process(process["pid"], process["arrival"], process["burst"], process["priority"]))
    #return process_list
        return [Process(**item) for item in json.load(file)]
processes = load_processes(path)
print(processes)
