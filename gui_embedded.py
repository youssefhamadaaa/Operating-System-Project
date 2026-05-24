#!/usr/bin/env python3
"""
gui_embedded.py - Embedded matplotlib GUI for scheduler
Usage: python gui_embedded.py
Requirements: matplotlib
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from scheduler_extended import Process, fcfs, sjf_nonpreemptive, priority_nonpreemptive, round_robin

def parse_processes_from_text(text):
    procs=[]
    for line in text.strip().splitlines():
        line=line.strip()
        if not line: continue
        parts=line.split()
        if len(parts) < 3:
            raise ValueError("Each line must have at least pid arrival burst")
        pid=int(parts[0]); arrival=int(parts[1]); burst=int(parts[2])
        priority=int(parts[3]) if len(parts)>3 else 0
        procs.append(Process(pid=pid, arrival=arrival, burst=burst, priority=priority))
    return procs

def run_schedule():
    txt = text_input.get("1.0", tk.END)
    try:
        procs = parse_processes_from_text(txt)
    except Exception as e:
        messagebox.showerror("Parse error", str(e)); return
    alg = alg_var.get()
    try:
        cs = int(cs_entry.get() or "0")
    except:
        cs = 0
    if alg == 'FCFS':
        res,g = fcfs(procs, cs)
    elif alg == 'SJF':
        res,g = sjf_nonpreemptive(procs, cs)
    elif alg == 'PRIORITY':
        res,g = priority_nonpreemptive(procs, cs)
    elif alg == 'RR':
        try: q=int(q_entry.get())
        except: messagebox.showerror("Input", "Enter a valid quantum for RR"); return
        res,g = round_robin(procs, q, cs)
    else:
        messagebox.showerror("Algorithm", "Select algorithm"); return
    out_text.delete("1.0", tk.END)
    header = f"{'PID':>3} | {'Arrival':>7} | {'Burst':>5} | {'Pri':>3} | {'Start':>5} | {'Comp':>5} | {'TAT':>4} | {'Wait':>4}\n"
    out_text.insert(tk.END, header); out_text.insert(tk.END, "-"*len(header) + "\n")
    for p in sorted(res, key=lambda x: x.pid):
        line = f"{p.pid:>3} | {p.arrival:>7} | {p.burst:>5} | {p.priority:>3} | "
        line += f"{(p.start if p.start is not None else '-'):>5} | {(p.completion if p.completion is not None else '-'):>5} | "
        line += f"{(p.turnaround if p.turnaround is not None else '-'):>4} | {(p.waiting if p.waiting is not None else '-'):>4}\n"
        out_text.insert(tk.END, line)
    tat_avg = sum(p.turnaround for p in res)/len(res) if res else 0
    wait_avg = sum(p.waiting for p in res)/len(res) if res else 0
    out_text.insert(tk.END, f"\nAverage Turnaround: {tat_avg:.2f}\nAverage Waiting: {wait_avg:.2f}\n")
    display_gantt_embedded(g, title=f"{alg} (CS={cs})")

def display_gantt_embedded(gantt, title="Gantt"):
    for widget in plot_frame.winfo_children():
        widget.destroy()
    fig = plt.Figure(figsize=(8, max(2, 0.6*len({pid for pid,_,_,_ in gantt if pid is not None})+0.8)))
    fig.patch.set_facecolor('#2b2b2b')
    ax = fig.add_subplot(111)
    ax.set_facecolor('#2b2b2b')
    pids = sorted({pid for pid,_,_,_ in gantt if pid is not None})
    y_map = {p: i+1 for i,p in enumerate(pids)}
    colors = {'proc':'tab:green', 'cs':'gold','idle':'#8b7355'}
    for item in gantt:
        pid, start, end, typ = item
        width = end-start
        if width <= 0: continue
        y = 0.5 if pid is None else y_map[pid]
        ax.barh(y, width, left=start, height=0.6, color=colors.get(typ,'tab:green'), edgecolor='#1a1a1a', alpha=0.85)
        mid = start + width/2
        label = 'Idle' if pid is None else f'P{pid}'
        txt = label if typ=='proc' else ('CS' if typ=='cs' else 'Idle')
        ax.text(mid, y, txt, va='center', ha='center', color='white', fontsize=8, weight='bold')
    ax.set_yticks(list(y_map.values())); ax.set_yticklabels([f'P{p}' for p in pids])
    ax.set_xlabel('Time', color='white'); ax.set_ylabel('Process', color='white')
    ax.set_title(title, color='white', weight='bold')
    ax.tick_params(colors='white'); ax.spines['bottom'].set_color('white'); ax.spines['top'].set_color('white')
    ax.spines['left'].set_color('white'); ax.spines['right'].set_color('white')
    ax.grid(axis='x', linestyle='--', alpha=0.3, color='white')
    fig.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=plot_frame); canvas.draw(); canvas.get_tk_widget().pack(fill='both', expand=1)

root = tk.Tk(); root.title("Process Scheduling - Embedded GUI"); root.geometry("1000x700")
root.configure(bg='#1e1e1e')
style = ttk.Style()
try:
    style.theme_use('clam')
except:
    pass
style.configure('TFrame', background='#1e1e1e')
style.configure('TLabel', background='#1e1e1e', foreground='#e0e0e0')
style.configure('TButton', background='#4a9eff', foreground='white', borderwidth=0, focuscolor='none')
style.map('TButton', background=[('active', '#5aaeff'), ('pressed', '#3a8eef')])
style.configure('TEntry', fieldbackground='#2b2b2b', foreground='white', borderwidth=1)
style.configure('TCombobox', fieldbackground='#2b2b2b', foreground='white', borderwidth=1)
main = ttk.Frame(root, padding=8); main.pack(fill='both', expand=1)
left = ttk.Frame(main); left.pack(side='left', fill='both', expand=0, padx=5, pady=5)
right = ttk.Frame(main); right.pack(side='right', fill='both', expand=1, padx=5, pady=5)
ttk.Label(left, text="Enter processes (one per line): pid arrival burst [priority]").pack(anchor='w')
text_input = scrolledtext.ScrolledText(left, width=36, height=18, bg='#2b2b2b', fg='#e0e0e0', insertbackground='white', selectbackground='#4a9eff')
text_input.pack(pady=5)
sample_text = "1 0 5 2\n2 1 3 1\n3 2 8 4\n4 3 6 2\n"; text_input.insert(tk.END, sample_text)
controls = ttk.Frame(left); controls.pack(fill='x', pady=5)
ttk.Label(controls, text="Algorithm:").grid(row=0, column=0, sticky='w')
alg_var = tk.StringVar(value='FCFS'); ttk.OptionMenu(controls, alg_var, 'FCFS', 'FCFS','SJF','RR','PRIORITY').grid(row=0, column=1, sticky='w')
ttk.Label(controls, text="Quantum (RR):").grid(row=1, column=0, sticky='w'); q_entry = ttk.Entry(controls, width=6); q_entry.grid(row=1, column=1, sticky='w'); q_entry.insert(0,'2')
ttk.Label(controls, text="Context switch time:").grid(row=2, column=0, sticky='w'); cs_entry = ttk.Entry(controls, width=6); cs_entry.grid(row=2, column=1, sticky='w'); cs_entry.insert(0,'0')
ttk.Button(controls, text="Run", command=run_schedule).grid(row=3, column=1, sticky='e', pady=6)
out_frame = ttk.Frame(right); out_frame.pack(fill='both', expand=0)
out_text = scrolledtext.ScrolledText(out_frame, width=60, height=10, bg='#2b2b2b', fg='#e0e0e0', insertbackground='white', selectbackground='#4a9eff')
out_text.pack(fill='both', expand=1)
plot_frame = ttk.Frame(right); plot_frame.pack(fill='both', expand=1)
plot_frame.configure(style='TFrame')
root.mainloop()
