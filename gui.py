import customtkinter as ctk
from tkinter import filedialog
import json
import cleaner as cl
import fileManip as fm

mode = "Dark"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def setWeights(container, weights, rowcol = "col", uniform = ""):
    for i, w in enumerate(weights):
        if rowcol == "col": container.grid_columnconfigure(i, weight = w, uniform = uniform)
        else: container.grid_rowconfigure(i, weight = w, uniform = uniform)


def shortenPath(path: str, chars: int = 10) -> str:
    return "..." + path[-chars:]

class Rule:
    def __init__(self, frame, organiserView, criteria):
        self.wildcard = ""
        self.path = ""

        self.criteria = criteria

        self.organiser = organiserView
        self.input = ctk.CTkEntry(frame, placeholder_text = "*.txt, *.mp3 ...")
        # self.input.grid(row = 0, column = 0, padx = 10, pady = 10, sticky = "nsew")
        self.moveFolder = ctk.CTkButton(frame, text="Select destination", width = 150, command=self.browse)
        # self.moveFolder.grid(row = 0, column = 1, padx = 10, pady = 10)

        self.input.bind("<KeyRelease>", lambda event: self.organiser.saveConfig())
        self.input.bind("<Return>", self.onEnter)
        self.input.bind("<BackSpace>", self.onBackspace)

    def onEnter(self, event):
        self.criteria.addRule()
        return "break"

    def onBackspace(self, event):
        if len(self.input.get()) == 0:
            self.criteria.deleteRule(self)
            return "break"

    def browse(self) -> str:
        self.path = filedialog.askdirectory()
        self.moveFolder.configure(text = self.path)
        self.organiser.saveConfig()
        return self.path
    
    def grid(self, row, column, padx, pady, sticky):
        self.input.grid(row = row, column = column, padx = padx, pady = pady, sticky = sticky)
        self.moveFolder.grid(row = row, column = column + 1, padx = padx, pady = pady, sticky = "w")

    def updateDisplay(self):
        self.input.delete(0, ctk.END)
        self.input.insert(0, self.wildcard)
        self.input.configure(placeholder_text = "*.txt, *.mp3 ...")
        self.moveFolder.configure(text = self.path if self.path != "" else "Select destination")


class Criteria(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.organiser = master
        self.running = False
        self.path = ""

        self.grid_columnconfigure(0, weight = 0)
        self.grid_columnconfigure(1, weight = 1)

        self.browseBtn = ctk.CTkButton(self, text="Select source",width = 150, command=self.browse)
        self.browseBtn.grid(row = 0, column = 0, padx = 10, pady = 10, sticky = "ew")

        self.ruleFrame = ctk.CTkFrame(self)
        self.ruleFrame.grid(row  = 0, column = 1, padx = 10, pady = 10, sticky = "nsew")    
        
        self.rules = [Rule(self.ruleFrame, self.organiser, self)]
        self.rules[0].grid(row = 0, column = 0, padx = 10, pady = 10, sticky = "nsew")

        self.deleteBtn = ctk.CTkButton(self, text="Remove", command=self.delete)
        self.deleteBtn.grid(row = 1, column = 0, padx = 10, pady = 10, sticky = "nsew")

        self.runBtn = ctk.CTkButton(self, text="Activate", command=self.run)
        self.runBtn.grid(row = 1, column = 1, padx = 10, pady = 10, sticky = "nsew")

    def getConfig(self):
        config = {} 
        config["folders"] = self.path
        config["running"] = self.running
        config["rules"] = []
        for rule in self.rules:
            
            rule.wildcard = rule.input.get()
            config["rules"].append({"wildcard" : rule.wildcard, "dest" : rule.path})
        return config
    
    def run(self):
        self.running = not self.running
        if self.running: self.runBtn.configure(text = "Deactivate")
        else: self.runBtn.configure(text = "Activate")
        self.organiser.saveConfig()
            
        
    def addRule(self):
        self.rules.append(Rule(self.ruleFrame, self.organiser, self))
        self.rules[-1].grid(row = len(self.rules), column = 0, padx = 10, pady = 10, sticky = "nsew")
        self.organiser.saveConfig()

    def deleteRule(self, rule_instance):
        if len(self.rules) <= 1:
            return
        idx = self.rules.index(rule_instance)
        focus_target = self.rules[idx - 1] if idx > 0 else self.rules[idx + 1]
        
        self.rules.remove(rule_instance)
        rule_instance.input.destroy()
        rule_instance.moveFolder.destroy()
        
        self.refresh_rules_layout()
        focus_target.input.focus_set()
        self.organiser.saveConfig()

    def refresh_rules_layout(self):
        for i, r in enumerate(self.rules):
            r.grid(row=i, column=0, padx=10, pady=5, sticky="ew")

    def delete(self):
        self.organiser.criteria.remove(self)
        self.destroy()
        self.organiser.saveConfig()

    def browse(self) -> str:
        self.path = filedialog.askdirectory()
        self.browseBtn.configure(text = self.path)
        self.organiser.saveConfig()
        return self.path

    def set(self, index):
        cn = self.organiser.config[index]
        self.path = cn["folders"]
        self.browseBtn.configure(text = self.path if self.path != "" else "Select source")
        while len(self.rules) < len(cn["rules"]):
            self.addRule()
        for i, rule in enumerate(self.rules):
            rule.wildcard = cn["rules"][i]["wildcard"]
            rule.path = cn["rules"][i]["dest"]
            rule.updateDisplay()
    

class OrganiserView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.criteria = []

        self.newButton = ctk.CTkButton(self, text = "+", command = self.addCriteria)
        self.newButton.grid(row = len(self.criteria)+1, column = 0, padx = 10, pady = 10, sticky = "ns")

        self.loadConfig()

    def addCriteria(self):
        newCr = Criteria(self)
        self.criteria.append(newCr)
        newCr.configure(fg_color = "gray30")
        self.refreshLayout()

    def refreshLayout(self):
        currRow = 0
        for cr in self.criteria:
            cr.grid(row=currRow, column=0, padx=10, pady=5, sticky="ew")
            currRow += 1
        self.newButton.grid(row=currRow, column=0, padx=10, pady=15, sticky="ns")

    def loadConfig(self):
        try:
            with open("config.json", "r") as f:
                self.config = json.loads(f.read())
        except:
            with open("config.json", "x") as f:
                f.write("[]")
                self.config = []

        for i, cn in enumerate(self.config):
            self.criteria.append(Criteria(self))
            self.criteria[-1].configure(fg_color = "gray30")
            self.criteria[-1].set(i)

        self.refreshLayout()

    def saveConfig(self):
        config = []
        for cr in self.criteria:
            config.append(cr.getConfig())
        
        with open("config.json", "w") as f:
            f.write(json.dumps(config))


class SearchView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.label = ctk.CTkLabel(self, text="Search Engine", font=ctk.CTkFont(size=18, weight="bold"))
        self.label.pack(pady=20)
        
        self.input = ctk.CTkEntry(self, placeholder_text="Type file extension or name...")
        self.input.pack(pady=10, fill="x", padx=40)

        self.displayResults = ctk.CTkLabel(self, text = "Results will appear here", font=ctk.CTkFont(size=18, weight="bold"))
        self.displayResults.pack(pady=20)

        self.input.bind("<Return>", self.search)
        self.results = ""
        self.gen = None

    def search(self, event):
        if self.gen is None: self.gen = fm.searchFile(filename = self.input.get(), dir = "C:/", rec = True)
        try:
            res = next(self.gen)
        except: return
        self.results += res
        self.results += '\n'
        self.displayResults.configure(text = self.results)
        self.search(event)


class MetadataView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.label = ctk.CTkLabel(self, text="Metadata Viewer & Editor", font=ctk.CTkFont(size=18, weight="bold"))
        self.label.pack(pady=20)



class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("File organiser")
        self.geometry("600x600")

        self.minsize(400, 400)
        self.maxsize(1000, 1000)

        self.navbarFrame = Navbar(self)

        self.navbarFrame.grid(row = 0, column = 0, padx = 10, pady = 10, sticky = "nsew")

        self.modeButton = ctk.CTkButton(self, text = mode, command = self.buttonCallback)
        self.modeButton.grid(row = 0, column = 1, padx = 10, pady = 20, sticky = "nesw")
        self.grid_rowconfigure(0, minsize = 100)

        setWeights(self, [0,4], "row", "")
        setWeights(self, [6,1], "col", "group1")

        self.mainFrame = ctk.CTkScrollableFrame(self)
        self.mainFrame.grid(row = 1, column = 0, padx = 10, pady = 10, sticky = "nsew", columnspan = 2)
        self.mainFrame.grid_rowconfigure(0, weight = 1)
        self.mainFrame.grid_columnconfigure(0, weight = 1)

        self.currentView = None
        self.switchView(0)


        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_closing(self):
        if hasattr(self, 'current_view') and isinstance(self.current_view, OrganiserView):
            self.current_view.saveConfig()
        
        self.destroy()

    def switchView(self, i):
        if self.currentView is not None:
            self.currentView.destroy()
        match i:
            case 0: self.currentView = OrganiserView(self.mainFrame)
            case 1: self.currentView = SearchView(self.mainFrame)
            case 2: self.currentView = MetadataView(self.mainFrame)

        self.currentView.grid(row = 0, column = 0, sticky = "nsew")


    def buttonCallback(self):
        global mode
        if mode == "Dark" : 
            mode = "Light"
            self.navbarFrame.setTextColor("black")
        else: 
            mode = "Dark"
            self.navbarFrame.setTextColor("white")
        ctk.set_appearance_mode(mode)
        self.modeButton.configure(text = mode)

class Navbar(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
    
        self.selected = 0
        self.app = master

        self.buttons = []
        self.buttons.append(ctk.CTkButton(self, text = "Organiser", command = lambda: self.select(0), hover = False))
        self.buttons[0].grid(row = 0, column = 0, padx = 10, pady = 10, sticky = "ns")
        self.buttons.append(ctk.CTkButton(self, text = "Search", command = lambda: self.select(1), hover = False))
        self.buttons[1].grid(row = 0, column = 1, padx = 10, pady = 10, sticky = "ns")
        self.buttons.append(ctk.CTkButton(self, text = "Metadata", command = lambda: self.select(2), hover = False))
        self.buttons[2].grid(row = 0, column = 2, padx = 10, pady = 10, sticky = "ns")


        self.mainColor = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
        self.frameColor = ctk.ThemeManager.theme["CTkFrame"]["fg_color"]
        self.buttons[1].configure(fg_color = self.frameColor)
        self.buttons[2].configure(fg_color = self.frameColor)
        setWeights(self, [1,1,1], "col")

        self.grid_rowconfigure(0, weight = 1)

    def select(self, i):
        self.buttons[self.selected].configure(fg_color = self.frameColor)
        self.buttons[i].configure(fg_color = self.mainColor)
        self.selected = i
        self.app.switchView(i)

    def setTextColor(self, color):
        for button in self.buttons:
            button.configure(text_color = color)



app = App()
if __name__ == "__main__":
    app.mainloop()

