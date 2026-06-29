import customtkinter as ctk
from tkinter import filedialog

mode = "Dark"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def setWeights(container, weights, rowcol = "col", uniform = ""):
    for i, w in enumerate(weights):
        if rowcol == "col": container.grid_columnconfigure(i, weight = w, uniform = uniform)
        else: container.grid_rowconfigure(i, weight = w, uniform = uniform)

class Criteria(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.organiser = master

        self.path = ""
        self.grid_columnconfigure(0, weight = 1)
        self.button = ctk.CTkButton(self, text = "Button")
        self.button.grid(row = 0, column = 2, padx = 10, pady = 10, sticky = "nsew")
        self.browse_btn = ctk.CTkButton(self, text="Organise folder", command=self.browse)
        self.browse_btn.grid(row = 0, column = 0, padx = 10, pady = 10, sticky = "nsew")

        # self.label = ctk.CTkLabel(self, text="Folder", font=ctk.CTkFont(size=14))
        # self.label.grid(row = 0, column = 1, padx = 10, pady = 10, sticky = "nsew")
        self.ruleFrame = ctk.CTkFrame(self)
        self.ruleFrame.grid(row  = 0, column = 2, padx = 10, pady = 10, sticky = "nsew")
        
        self.input = ctk.CTkEntry(self.ruleFrame, placeholder_text = "*.txt, *.mp3 ...")
        self.input.grid(row = 0, column = 0, padx = 10, pady = 10, sticky = "nsew")
        self.moveFolder = ctk.CTkButton(self.ruleFrame, text="Move to folder", command=self.browse)
        self.moveFolder.grid(row = 0, column = 1, padx = 10, pady = 10, sticky = "nsew")

        self.deleteBtn = ctk.CTkButton(self, text="Delete", command=self.delete)
        self.deleteBtn.grid(row = 1, column = 0, padx = 10, pady = 10, sticky = "nsew")
        
    def delete(self):
        self.organiser.criteria.remove(self)
        self.destroy()

    def browse(self):
        self.path = filedialog.askdirectory()
        self.label.configure(text = "Folder")
        print(f"Selected: {self.path}")


class OrganiserView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        

        self.grid_columnconfigure(0, weight=1)
        self.criteria = []

        self.newButton = ctk.CTkButton(self, text = "Add new criteria", command = self.addCriteria)
        self.newButton.grid(row = len(self.criteria)+1, column = 0, padx = 10, pady = 10, sticky = "ns")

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

class SearchView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        self.label = ctk.CTkLabel(self, text="Search Engine", font=ctk.CTkFont(size=18, weight="bold"))
        self.label.pack(pady=20)
        
        self.entry = ctk.CTkEntry(self, placeholder_text="Type file extension or name...")
        self.entry.pack(pady=10, fill="x", padx=40)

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

