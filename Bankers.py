import tkinter as tk
from tkinter import messagebox

class BankersAlgorithmGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Banker's Algorithm Simulation")

        self.n_var = tk.IntVar(value=3)
        self.m_var = tk.IntVar(value=3)

        self.setup_ui()

    def setup_ui(self):
        tk.Label(self.root, text="Created by: D Sai Sri Harshit, Veeranjaneya Reddy, Sushant", fg="green", font=("Helvetica", 10)).grid(row=0, column=0, columnspan=6, pady=5)

        tk.Label(self.root, text="Number of Processes:").grid(row=1, column=0)
        tk.Entry(self.root, textvariable=self.n_var).grid(row=1, column=1)

        tk.Label(self.root, text="Number of Resources:").grid(row=2, column=0)
        tk.Entry(self.root, textvariable=self.m_var).grid(row=2, column=1)

        tk.Button(self.root, text="Set Matrices", command=self.create_matrix_fields, bg="orange").grid(row=3, column=0, columnspan=2, pady=5)

    def create_matrix_fields(self):
        self.n = self.n_var.get()
        self.m = self.m_var.get()

        self.Allocation = [[0]*self.m for _ in range(self.n)]
        self.Max = [[0]*self.m for _ in range(self.n)]
        self.Available = [0]*self.m
        self.Need = [[0]*self.m for _ in range(self.n)]
        self.entries = {}

        for widget in self.root.grid_slaves():
            if int(widget.grid_info()["row"]) > 3:
                widget.destroy()

        # Allocation Matrix
        tk.Label(self.root, text="Allocation Matrix").grid(row=4, column=0, columnspan=self.m)
        for i in range(self.n):
            tk.Label(self.root, text=f"P{i}").grid(row=5+i, column=0)
            for j in range(self.m):
                e = tk.Entry(self.root, width=5)
                e.grid(row=5+i, column=1+j)
                self.entries[f"A{i}{j}"] = e

        # Max Matrix
        tk.Label(self.root, text="Max Matrix").grid(row=5+self.n, column=0, columnspan=self.m)
        for i in range(self.n):
            tk.Label(self.root, text=f"P{i}").grid(row=6+self.n+i, column=0)
            for j in range(self.m):
                e = tk.Entry(self.root, width=5)
                e.grid(row=6+self.n+i, column=1+j)
                self.entries[f"M{i}{j}"] = e

        # Available Vector
        tk.Label(self.root, text="Available Resources").grid(row=6+2*self.n, column=0, columnspan=self.m)
        for j in range(self.m):
            e = tk.Entry(self.root, width=5)
            e.grid(row=7+2*self.n, column=j)
            self.entries[f"Av{j}"] = e

        # Buttons
        tk.Button(self.root, text="Check Safe State", command=self.run_safe_check, bg="lightgreen").grid(row=8+2*self.n, column=0, columnspan=self.m, pady=5)
        tk.Button(self.root, text="Simulate Request", command=self.open_request_window, bg="cyan").grid(row=9+2*self.n, column=0, columnspan=self.m, pady=5)

        # Preload safe example
        self.preload_example()

    def preload_example(self):
        alloc = [[0, 1, 0], [2, 0, 0], [2, 0, 2]]
        max_ = [[7, 5, 3], [3, 2, 2], [9, 0, 2]]
        avail = [3, 3, 2]

        for i in range(self.n):
            for j in range(self.m):
                self.entries[f"A{i}{j}"].insert(0, str(alloc[i][j]))
                self.entries[f"M{i}{j}"].insert(0, str(max_[i][j]))
        for j in range(self.m):
            self.entries[f"Av{j}"].insert(0, str(avail[j]))

    def run_safe_check(self):
        try:
            for i in range(self.n):
                for j in range(self.m):
                    self.Allocation[i][j] = int(self.entries[f"A{i}{j}"].get())
                    self.Max[i][j] = int(self.entries[f"M{i}{j}"].get())
            for j in range(self.m):
                self.Available[j] = int(self.entries[f"Av{j}"].get())

            for i in range(self.n):
                for j in range(self.m):
                    self.Need[i][j] = self.Max[i][j] - self.Allocation[i][j]

            safe, sequence = self.check_safe_sequence()
            if safe:
                messagebox.showinfo("Safe State", f"System is SAFE.\nSafe sequence: {' → '.join(sequence)}")
            else:
                messagebox.showerror("Unsafe State", "System is NOT in a safe state.")

        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid integers.")

    def check_safe_sequence(self):
        Work = self.Available.copy()
        Finish = [False]*self.n
        sequence = []

        while len(sequence) < self.n:
            progress = False
            for i in range(self.n):
                if not Finish[i] and all(self.Need[i][j] <= Work[j] for j in range(self.m)):
                    for j in range(self.m):
                        Work[j] += self.Allocation[i][j]
                    Finish[i] = True
                    sequence.append(f"P{i}")
                    progress = True
            if not progress:
                return False, []
        return True, sequence

    def open_request_window(self):
        req_win = tk.Toplevel(self.root)
        req_win.title("Resource Request")

        tk.Label(req_win, text="Process No (0-based):").grid(row=0, column=0)
        p_var = tk.IntVar()
        tk.Entry(req_win, textvariable=p_var).grid(row=0, column=1)

        tk.Label(req_win, text="Request Vector:").grid(row=1, column=0)
        req_entries = []
        for j in range(self.m):
            e = tk.Entry(req_win, width=5)
            e.grid(row=1, column=1+j)
            req_entries.append(e)

        def submit_request():
            try:
                p = p_var.get()
                req = [int(e.get()) for e in req_entries]

                if any(req[j] > self.Need[p][j] for j in range(self.m)):
                    messagebox.showerror("Request Error", "Request exceeds process need.")
                    return
                if any(req[j] > self.Available[j] for j in range(self.m)):
                    messagebox.showerror("Request Error", "Resources not available. Process must wait.")
                    return

                # Tentative allocation
                for j in range(self.m):
                    self.Available[j] -= req[j]
                    self.Allocation[p][j] += req[j]
                    self.Need[p][j] -= req[j]

                safe, seq = self.check_safe_sequence()
                if safe:
                    messagebox.showinfo("Request Granted", f"Request approved.\nNew safe sequence: {' → '.join(seq)}")
                else:
                    messagebox.showerror("Unsafe Request", "Request leads to unsafe state. Rolling back.")
                    for j in range(self.m):
                        self.Available[j] += req[j]
                        self.Allocation[p][j] -= req[j]
                        self.Need[p][j] += req[j]

            except ValueError:
                messagebox.showerror("Input Error", "Enter valid integers.")

        tk.Button(req_win, text="Submit Request", command=submit_request, bg="lightblue").grid(row=2, column=0, columnspan=self.m+1, pady=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = BankersAlgorithmGUI(root)
    root.mainloop()
