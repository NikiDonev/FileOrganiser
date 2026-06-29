import customtkinter as ctk
from tkinter import filedialog
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def buttonCallback():
    print("Button Pressed")

app = ctk.CTk()
app.title("File organiser")
app.geometry("400x150")

button = ctk.CTkButton(app, text = "Click", command = buttonCallback)
button.grid(row = 1, column = 1, padx = 20, pady = 20, sticky = "nsew")
app.grid_columnconfigure(0, weight = 1)
app.grid_columnconfigure(1, weight = 1)
app.grid_columnconfigure(2, weight = 1)
app.grid_rowconfigure(0, weight = 1)
app.grid_rowconfigure(1, weight = 2)
app.grid_rowconfigure(2, weight = 1)

check1 = ctk.CTkButton(app, text = "Check 1")
check1.grid(row = 0, column  = 0, padx = 20, pady = (0, 20), sticky = "nsew")
check2 = ctk.CTkButton(app, text="checkbox 2")
check2.grid(row=2, column=2, padx=20, pady=(0, 20), sticky="nsew")



if __name__ == "__main__":
    app.mainloop()

