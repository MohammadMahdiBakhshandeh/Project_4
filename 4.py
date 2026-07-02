import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from scipy import signal
import matplotlib.pyplot as plt



class TransferFunction:

    def __init__(self, system_type, K, zeta, wn):
        self.system_type = system_type
        self.K = K
        self.zeta = zeta
        self.wn = wn

    def create(self):

        if self.system_type == "First Order":

            numerator = [self.K]

            denominator = [1, self.wn]

        else:

            numerator = [self.K * self.wn ** 2]

            denominator = [
                1,
                2 * self.zeta * self.wn,
                self.wn ** 2
            ]

        return signal.TransferFunction(
            numerator,
            denominator
        )


class StepResponse:

    def __init__(self, transfer_function):
        self.tf = transfer_function

    def calculate(self):

        t, y = signal.step(self.tf)

        return t, y

class Analyzer:

    def __init__(self, t, y):

        self.t = t
        self.y = y

    def overshoot(self):

        final_value = self.y[-1]

        peak = np.max(self.y)

        if final_value == 0:
            return 0

        return max(
            0,
            (peak - final_value)
            / final_value * 100
        )

    def settling_time(self):

        final_value = self.y[-1]

        upper = final_value * 1.02
        lower = final_value * 0.98

        for i in range(len(self.y)):

            if np.all(
                (self.y[i:] >= lower)
                &
                (self.y[i:] <= upper)
            ):
                return self.t[i]

        return self.t[-1]

    def rise_time(self):

        final_value = self.y[-1]

        t10 = None
        t90 = None

        for i in range(len(self.y)):

            if t10 is None and \
                    self.y[i] >= 0.1 * final_value:
                t10 = self.t[i]

            if t90 is None and \
                    self.y[i] >= 0.9 * final_value:
                t90 = self.t[i]

        if t10 is None or t90 is None:
            return 0

        return t90 - t10


class Plotter:

    @staticmethod
    def plot(t, y):

        plt.figure(figsize=(8, 5))

        plt.plot(
            t,
            y,
            linewidth=2,
            label="Step Response"
        )

        plt.title("Step Response")

        plt.xlabel("Time (sec)")
        plt.ylabel("Output")

        plt.grid(True)
        plt.legend()

        plt.show()


class ControlGUI:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Control System Analyzer"
        )

        self.root.geometry("450x500")

        self.create_widgets()

    def create_widgets(self):

        tk.Label(
            self.root,
            text="System Type"
        ).pack(pady=5)

        self.system_type = tk.StringVar()

        combo = ttk.Combobox(
            self.root,
            textvariable=self.system_type,
            values=[
                "First Order",
                "Second Order"
            ]
        )

        combo.current(1)
        combo.pack()

        tk.Label(
            self.root,
            text="Gain K"
        ).pack()

        self.k_entry = tk.Entry(self.root)
        self.k_entry.insert(0, "1")
        self.k_entry.pack()

        tk.Label(
            self.root,
            text="Damping Ratio (ζ)"
        ).pack()

        self.zeta_entry = tk.Entry(self.root)
        self.zeta_entry.insert(0, "0.5")
        self.zeta_entry.pack()

        tk.Label(
            self.root,
            text="Natural Frequency (ωn)"
        ).pack()

        self.wn_entry = tk.Entry(self.root)
        self.wn_entry.insert(0, "4")
        self.wn_entry.pack()

        tk.Button(
            self.root,
            text="Analyze",
            command=self.analyze
        ).pack(pady=10)

        self.result_label = tk.Label(
            self.root,
            text="Results",
            justify="left",
            font=("Arial", 11)
        )

        self.result_label.pack(pady=20)

    def analyze(self):

        try:

            system_type = (
                self.system_type.get()
            )

            K = float(
                self.k_entry.get()
            )

            zeta = float(
                self.zeta_entry.get()
            )

            wn = float(
                self.wn_entry.get()
            )

            tf = TransferFunction(
                system_type,
                K,
                zeta,
                wn
            )

            system = tf.create()

            response = StepResponse(system)

            t, y = response.calculate()

            analyzer = Analyzer(t, y)

            overshoot = (
                analyzer.overshoot()
            )

            settling_time = (
                analyzer.settling_time()
            )

            rise_time = (
                analyzer.rise_time()
            )

            self.result_label.config(
                text=
                f"Overshoot = {overshoot:.2f}%\n\n"
                f"Settling Time = {settling_time:.2f} s\n\n"
                f"Rise Time = {rise_time:.2f} s"
            )

            Plotter.plot(t, y)

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )



root = tk.Tk()

app = ControlGUI(root)

root.mainloop()