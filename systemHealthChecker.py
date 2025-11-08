'''
Eli Bryant
System Health Checker
Reads CPU, Ram, and Disk usage in real time and checks if firewall in enabled
'''

#Libraries
import sys
import time
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
import psutil
import inspect
import subprocess


#creat class for base applicatnion
class sysApp(tk.Tk):
    def __init__(self):
        super().__init__() #Calls tk.Tk initializer to set up window before customization
        self.title("System Health Tracker") #Customization via title
        self.geometry("800x600") #customization via size
        
        #set up lists for data to be collected
        self.cpuUsage = []
        self.memoryUsage = []
        self.timestamps = []
        self.diskUsage = []
        
        #container for frames
        self.container = tk.Frame(self) #this acts as a stack to hold all pages togethor
        self.container.pack(fill="both", expand=True)
        
        #keep track of frames
        self.frames = {} #keeps different frame names stored to make it easier to switch between
        
        #dynamically detect and load all frames
        self.loadPages()
        
        #start on main menu
        self.showFrame(mainScreen)

    def loadPages(self):
        #finds and initializes tk.Frame subclasses
        currentModule = sys.modules[__name__] #get a reference to this module object (inspect will look here)
        
        #iterate over all defined classes in current module
        for name, obj in inspect.getmembers(currentModule, inspect.isclass):
            #filter so only subclasses of tk.Frame make it through, not tk.Frame itself
            if issubclass(obj, tk.Frame) and obj is not tk.Frame:
                frame = obj(parent=self.container, controller=self)
                self.frames[obj] = frame
                frame.grid(row=0,column=0, sticky="nsew")
                
    def showFrame(self, frameClass):
        frame = self.frames[frameClass]
        frame.tkraise()
                

#class for main screen
class mainScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        tk.Label(self, text="System Health Tracker").pack(pady=30)
        
        tk.Button(self, text="Check CPU and Memory Usage", command=lambda: controller.showFrame(usageGraphPage)).pack(pady=10)
        tk.Button(self, text="Check Firewall Status (Windows Only)", command=lambda: controller.showFrame(firewallCheck)).pack(pady=10)
        tk.Button(self, text="Exit", command=controller.quit).pack(pady=10)
        
        
#class for usage graph
class usageGraphPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.fig = Figure(figsize=(6, 4), dpi=100)
        self.plot = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvasWidget = self.canvas.get_tk_widget()
        self.canvasWidget.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Button(self, text="Back to Main Menu", command=self.stopGraph).pack(pady=10)

        self.running = False
        self.startGraph()

    def startGraph(self):
        if not self.running:
            self.running = True
            self.updateGraph()

    def stopGraph(self):
        self.running = False
        self.controller.showFrame(mainScreen)

    def updateGraph(self):
        if not self.running:
            return

        cpu = psutil.cpu_percent(interval=9)

        mem = psutil.virtual_memory().percent

        timestamp = time.strftime("%H:%M:%S")
        
        disk = psutil.disk_usage('/').percent

        data = self.controller
        data.cpuUsage.append(cpu)
        data.memoryUsage.append(mem)
        data.timestamps.append(timestamp)
        data.diskUsage.append(disk)

        if len(data.cpuUsage) > 6:
            data.cpuUsage.pop(0)
            data.memoryUsage.pop(0)
            data.timestamps.pop(0)
            data.diskUsage.pop(0)

        self.plot.clear()
        self.plot.plot(data.timestamps, data.cpuUsage, color="blue", label="CPU Usage")
        self.plot.plot(data.timestamps, data.memoryUsage, color="green", label="Memory Usage")
        self.plot.plot(data.timestamps, data.diskUsage, color="red", label="Disk Usage")
        self.plot.set_title("Real-Time CPU, Memory, and Disk Usage")
        self.plot.set_xlabel("Time")
        self.plot.set_ylabel("Usage (%)")
        self.plot.set_ylim(0, 100)
        self.plot.legend()
        self.canvas.draw()

        self.after(1000, self.updateGraph)
        

#class for firewall checking
class firewallCheck(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        result = subprocess.run(["netsh", "advfirewall", "show", "allprofiles"], capture_output=True, text=True)
        if "State ON" in result.stdout:
            self.firewallTrue()
        else:
            self.firewallFalse()
        
        tk.Button(self, text="Back to Main Menu", command=self.stopCheck).pack(pady=10)
        
    def firewallTrue(self):
        tk.Label(self, text="Firewall is Enabled", fg="green").pack(pady=10)
        
    def firewallFalse(self):
        tk.Label(self, text="Firewall is Disabled", fg="green").pack(pady=10)
        
    def stopCheck(self):
        self.controller.showFrame(mainScreen)
        

#Launch app
if __name__ == "__main__":
    app = sysApp()
    app.mainloop()