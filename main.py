import tkinter as tk
from tkinter import filedialog


def open_file():
    filepath=filedialog.askopenfilename(filetypes=[("Text Files","*.txt"),("All Files","*.*")])
    if filepath:
        with open(filepath,"r") as f:
            text.delete("1.0",tk.END)
            text.insert(tk.END,f.read())
def save_file():
    filepath=filedialog.asksaveasfilename(defaultextension=".txt",filetypes=[("Text Files","*.txt"),("All Files","*.*")])
    if filepath:
        with open(filepath,"w") as f:
            f.write(text.get("1.0",tk.END))




window=tk.Tk()
window.title("Simple Text Editor")
window.geometry("600x400")


text=tk.Text(window,wrap="word")
text.pack(expand=True,fill="both")


open_btn=tk.Button(window,text="Open",width=10,command=open_file)
open_btn.pack(side="left",padx=10,pady=5)


save_btn=tk.Button(window,text="Save",width=10,command=save_file)
save_btn.pack(side="left",padx=10,pady=5)


window.mainloop()

