#!/usr/bin/env python3
"""
scheduler_extended.py - Process Scheduling Simulator (extended)

Features:
- FCFS
- SJF (non-preemptive)
- Priority (non-preemptive)
- Round Robin
- Context switch overhead support
- Gantt chart (matplotlib)
- CLI menu
"""
from dataclasses import dataclass
from typing import List, Tuple, Optional
import copy
import matplotlib.pyplot as plt
from collections import deque

@dataclass
class Process:
    pid: int
    arrival: int
    burst: int
    priority: int = 0
    start: Optional[int] = None
    completion: Optional[int] = None
    turnaround: Optional[int] = None
    waiting: Optional[int] = None
    remaining: Optional[int] = None
    def __post_init__(self):
        self.remaining = self.burst

def print_table(processes: List[Process]):
    header = f"{'PID':>3} | {'Arrival':>7} | {'Burst':>5} | {'Pri':>3} | {'Start':>5} | {'Comp':>5} | {'TAT':>4} | {'Wait':>4}"
    print(header)
    print("-"*len(header))
    for p in sorted(processes, key=lambda x: x.pid):
        print(f"{p.pid:>3} | {p.arrival:>7} | {p.burst:>5} | {p.priority:>3} | "
              f"{(p.start if p.start is not None else '-'):>5} | {(p.completion if p.completion is not None else '-'):>5} | "
              f"{(p.turnaround if p.turnaround is not None else '-'):>4} | {(p.waiting if p.waiting is not None else '-'):>4}")

def plot_gantt(gantt: List[Tuple[Optional[int],int,int,str]], title="Gantt Chart", save_path: Optional[str]=None):
    if not gantt:
        print("No gantt to plot.")
        return
    pids = sorted({pid for pid,_,_,_ in gantt if pid is not None})
    y_map = {p: i+1 for i,p in enumerate(pids)}
    fig, ax = plt.subplots(figsize=(10, max(2, 0.6*len(pids)+1)))
    colors = {'proc':'tab:blue', 'cs':'tab:gray','idle':'tab:orange'}
    for item in gantt:
        pid, start, end, typ = item
        width = end - start
        if width <= 0:
            continue
        y = 0.5 if pid is None else y_map[pid]
        ax.barh(y, width, left=start, height=0.6, color=colors.get(typ,'tab:blue'), edgecolor='k', alpha=0.85)
        mid = start + width/2
        label = 'Idle' if pid is None else f'P{pid}'
        txt = label if typ=='proc' else ('CS' if typ=='cs' else 'Idle')
        ax.text(mid, y, txt, va='center', ha='center', color='white', fontsize=8)
    ax.set_yticks(list(y_map.values()))
    ax.set_yticklabels([f'P{p}' for p in pids])
    ax.set_xlabel('Time')
    ax.set_title(title)
    ax.grid(axis='x', linestyle='--', alpha=0.4)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path)
    plt.show()

def maybe_add_context_switch(prev_pid, next_pid, time, cs_time, gantt):
    if prev_pid is not None and prev_pid != next_pid and cs_time > 0:
        start = time; end = time + cs_time
        gantt.append((prev_pid, start, end, 'cs'))
        time = end
    return time

def fcfs(orig: List[Process], cs_time: int=0):
    procs = copy.deepcopy(orig)
    procs.sort(key=lambda p: (p.arrival, p.pid))
    time = 0; gantt = []; prev_pid = None
    for p in procs:
        if time < p.arrival:
            gantt.append((None,time,p.arrival,'idle')); time = p.arrival; prev_pid = None
        time = maybe_add_context_switch(prev_pid, p.pid, time, cs_time, gantt)
        p.start = time; p.completion = time + p.burst
        p.turnaround = p.completion - p.arrival; p.waiting = p.start - p.arrival
        gantt.append((p.pid, p.start, p.completion, 'proc')); time = p.completion; prev_pid = p.pid
    return procs, gantt

def sjf_nonpreemptive(orig: List[Process], cs_time:int=0):
    procs = copy.deepcopy(orig); time = 0; completed = []; remaining = procs[:]; gantt = []; prev_pid = None
    while remaining:
        available = [p for p in remaining if p.arrival <= time]
        if not available:
            next_arrival = min(remaining, key=lambda x: x.arrival).arrival
            gantt.append((None,time,next_arrival,'idle')); time = next_arrival; prev_pid = None
            available = [p for p in remaining if p.arrival <= time]
        chosen = min(available, key=lambda x: (x.burst, x.arrival, x.pid))
        time = maybe_add_context_switch(prev_pid, chosen.pid, time, cs_time, gantt)
        chosen.start = time; chosen.completion = time + chosen.burst
        chosen.turnaround = chosen.completion - chosen.arrival; chosen.waiting = chosen.start - chosen.arrival
        gantt.append((chosen.pid, chosen.start, chosen.completion,'proc')); time = chosen.completion; prev_pid = chosen.pid
        completed.append(chosen); remaining.remove(chosen)
    completed.sort(key=lambda p: p.pid); return completed, gantt

def priority_nonpreemptive(orig: List[Process], cs_time:int=0):
    procs = copy.deepcopy(orig); time = 0; completed = []; remaining = procs[:]; gantt = []; prev_pid = None
    while remaining:
        available = [p for p in remaining if p.arrival <= time]
        if not available:
            next_arrival = min(remaining, key=lambda x: x.arrival).arrival
            gantt.append((None,time,next_arrival,'idle')); time = next_arrival; prev_pid = None
            available = [p for p in remaining if p.arrival <= time]
        chosen = min(available, key=lambda x: (x.priority, x.arrival, x.pid))
        time = maybe_add_context_switch(prev_pid, chosen.pid, time, cs_time, gantt)
        chosen.start = time; chosen.completion = time + chosen.burst
        chosen.turnaround = chosen.completion - chosen.arrival; chosen.waiting = chosen.start - chosen.arrival
        gantt.append((chosen.pid, chosen.start, chosen.completion,'proc')); time = chosen.completion; prev_pid = chosen.pid
        completed.append(chosen); remaining.remove(chosen)
    completed.sort(key=lambda p: p.pid); return completed, gantt

def round_robin(orig: List[Process], quantum: int, cs_time:int=0):
    procs = copy.deepcopy(orig); procs.sort(key=lambda p: (p.arrival, p.pid))
    time = 0; gantt = []; prev_pid = None; q = deque(); i = 0; n = len(procs)
    while i < n and procs[i].arrival <= time:
        q.append(procs[i]); i += 1
    if not q and i < n:
        gantt.append((None,time,procs[0].arrival,'idle')); time = procs[0].arrival; q.append(procs[0]); i = 1
    while q:
        p = q.popleft()
        time = maybe_add_context_switch(prev_pid, p.pid, time, cs_time, gantt)
        if p.start is None: p.start = time
        exec_time = min(quantum, p.remaining); start = time; end = time + exec_time
        gantt.append((p.pid,start,end,'proc')); time = end; p.remaining -= exec_time
        while i < n and procs[i].arrival <= time:
            q.append(procs[i]); i += 1
        if p.remaining > 0:
            q.append(p); prev_pid = p.pid
        else:
            p.completion = time; p.turnaround = p.completion - p.arrival; p.waiting = p.turnaround - p.burst; prev_pid = p.pid
            if not q and i < n and time < procs[i].arrival:
                gantt.append((None,time,procs[i].arrival,'idle')); time = procs[i].arrival
    finished = sorted(procs, key=lambda p: p.pid); return finished, gantt

def sample_processes():
    arr = [(1,0,5,2),(2,1,3,1),(3,2,8,4),(4,3,6,2)]
    return [Process(pid=x[0], arrival=x[1], burst=x[2], priority=x[3]) for x in arr]

def read_from_keyboard():
    print("Enter processes one per line: pid arrival burst priority")
    print("Empty line to finish.")
    procs=[]
    while True:
        try:
            line = input().strip()
        except EOFError:
            break
        if not line:
            break
        parts = line.split()
        pid = int(parts[0]); arrival = int(parts[1]); burst = int(parts[2])
        priority = int(parts[3]) if len(parts) > 3 else 0
        procs.append(Process(pid, arrival, burst, priority))
    return procs

def run_menu():
    print("==== Scheduler Extended ====")
    print("1. FCFS") ; print("2. SJF (non-preemptive)") ; print("3. Round Robin") ; print("4. Priority (non-preemptive)") ; print("5. Use sample and run all") ; print("6. Manual input")
    try:
        choice = int(input("Choice: ").strip())
    except:
        print("Invalid choice"); return
    try:
        cs_time = int(input("Context switch time (enter 0 to disable): ").strip() or "0")
    except:
        cs_time = 0
    if choice == 1:
        procs = sample_processes(); res,g = fcfs(procs, cs_time); print_table(res); plot_gantt(g, title=f"FCFS (CS={cs_time})")
    elif choice == 2:
        procs = sample_processes(); res,g = sjf_nonpreemptive(procs, cs_time); print_table(res); plot_gantt(g, title=f"SJF (CS={cs_time})")
    elif choice == 3:
        procs = sample_processes(); q = int(input("Enter quantum (2 suggested): ").strip() or "2"); res,g = round_robin(procs, q, cs_time); print_table(res); plot_gantt(g, title=f"RR (q={q}, CS={cs_time})")
    elif choice == 4:
        procs = sample_processes(); res,g = priority_nonpreemptive(procs, cs_time); print_table(res); plot_gantt(g, title=f"Priority (CS={cs_time})")
    elif choice == 5:
        procs = sample_processes()
        for c in [1,2,4,3]:
            if c==1:
                res,g = fcfs(procs, cs_time); print("\nFCFS"); print_table(res); plot_gantt(g, title=f"FCFS (CS={cs_time})")
            elif c==2:
                res,g = sjf_nonpreemptive(procs, cs_time); print("\nSJF"); print_table(res); plot_gantt(g, title=f"SJF (CS={cs_time})")
            elif c==4:
                res,g = priority_nonpreemptive(procs, cs_time); print("\nPriority"); print_table(res); plot_gantt(g, title=f"Priority (CS={cs_time})")
            elif c==3:
                q = int(input("\nEnter quantum for RR (suggest 2): ") or "2"); res,g = round_robin(procs, q, cs_time); print("\nRR"); print_table(res); plot_gantt(g, title=f"RR (q={q}, CS={cs_time})")
    elif choice == 6:
        procs = read_from_keyboard(); alg = int(input("Choose alg: 1-FCFS 2-SJF 3-RR 4-Priority: ").strip())
        if alg==3:
            q=int(input("Quantum: ").strip()); res,g = round_robin(procs, q, cs_time)
        elif alg==1:
            res,g = fcfs(procs, cs_time)
        elif alg==2:
            res,g = sjf_nonpreemptive(procs, cs_time)
        elif alg==4:
            res,g = priority_nonpreemptive(procs, cs_time)
        else:
            print("Unknown"); return
        print_table(res); plot_gantt(g, title=f"Schedule (CS={cs_time})")
    else:
        print("Unknown menu option")

if __name__ == "__main__":
    run_menu()
