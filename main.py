from subprocess import CREATE_NEW_CONSOLE
import subprocess
import sys
from pathlib import Path
from tkinter import *
from tkinter.filedialog import asksaveasfilename, askopenfilename, askdirectory
from tkinter import ttk

# VARIABLES

currentOpenFile = None
currentProjectPath = None

# FUNCTIONS

def runPythonCode():
    
    if currentOpenFile is not None:
        command = f"cd {Path(currentOpenFile).parent} && python3 {Path(currentOpenFile).name}"
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output, error = process.communicate()
        outputArea.delete("1.0", END)
        if output:
            outputArea.insert("1.0", output.decode())
        if error:
            outputArea.insert("1.0", error.decode())
    else:
        code = editorArea.get("1.0", END)
        exec(code)    
    

    
    #print("Hello, World!")

def runCCodeEditor():
    if currentOpenFile is not None:
        command = f"cd {Path(currentOpenFile).parent} && cc {Path(currentOpenFile).name} -o temp_executable && temp_executable"
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output, error = process.communicate()
        outputArea.delete("1.0", END)
        if output:
            outputArea.insert("1.0", output.decode())
        if error:
            outputArea.insert("1.0", error.decode())

def runCCodeTerminal():
    if currentOpenFile is not None:
        command = f"cd {Path(currentOpenFile).parent} && cc {Path(currentOpenFile).name} -o temp_executable && temp_executable"
        subprocess.Popen(command, shell=True, creationflags=CREATE_NEW_CONSOLE)

def buildCCode():
    if currentOpenFile is not None:
        command = f"cd {Path(currentOpenFile).parent} && cc {Path(currentOpenFile).name} -o temp_executable"
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output, error = process.communicate()
        outputArea.delete("1.0", END)
        if output:
            outputArea.insert("1.0", output.decode())
        if error:
            outputArea.insert("1.0", error.decode())

def newFile():
    global currentOpenFile
    editorArea.delete("1.0", END)
    currentOpenFile = None

def openFolder():
    global currentProjectPath
    folderPath = askdirectory()
    if not folderPath:
        return
    currentProjectPath = folderPath
    # populate treeview with folder contents
    def clear_tree():
        for item in treeview.get_children():
            treeview.delete(item)

    def populate_tree(path: Path, parent=""):
        try:
            entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except PermissionError:
            return
        for entry in entries:
            iid = str(entry.resolve())
            if entry.is_dir():
                treeview.insert(parent, "end", iid=iid, text=entry.name)
                populate_tree(entry, iid)
            else:
                treeview.insert(parent, "end", iid=iid, text=entry.name)

    clear_tree()
    populate_tree(Path(currentProjectPath))

def openFile():
    global currentOpenFile
    filePath = askopenfilename(filetypes=[("Python Files", "*.py"), ("C Files", "*.c"), ("Header Files", "*.h"), ("Ruby Files", "*.rb"), ("Text Files", "*.txt")])
    with open(filePath, "r") as file:
        code = file.read()
        editorArea.delete("1.0", END)
        editorArea.insert("1.0", code)
        currentOpenFile = filePath
        print(currentOpenFile)

def save():
    global currentOpenFile
    if currentOpenFile is None:
        saveAs()
    else:
        with open(currentOpenFile, "w") as file:
            code = editorArea.get("1.0", END)
            file.write(code)

def saveAs():
    savepath = asksaveasfilename(filetypes=[("Python Files", "*.py"), ("C Files", "*.c"), ("Header Files", "*.h"), ("Ruby Files", "*.rb"), ("Text Files", "*.txt")])
    with open(savepath, "w") as file:
        code = editorArea.get("1.0", END)
        file.write(code)
        currentOpenFile = savepath


# Create Window
window = Tk()
window.title("MilkTea IDE")

# Set Up Menu Bar
menuBar = Menu(window, bg="gray35", fg="white")
fileBar = Menu(menuBar, tearoff=0, bg="gray35", fg="white")
runBar = Menu(menuBar, tearoff=0, bg="gray35", fg="white")
buildBar = Menu(menuBar, tearoff=0, bg="gray35", fg="white")
helpBar = Menu(menuBar, tearoff=0, bg="gray35", fg="white")

fileBar.add_command(label="New", command=newFile)
fileBar.add_command(label="Open File", command=openFile)
fileBar.add_command(label="Open Folder (Project)", command=openFolder)
fileBar.add_command(label="Save", command=save)
fileBar.add_command(label="Save As", command=saveAs)
fileBar.add_command(label="Exit", command=window.quit)

runBar.add_command(label="Run Python Code", command=runPythonCode)
runBar.add_command(label="Run C Code (In Editor)", command=runCCodeEditor)
runBar.add_command(label="Run C Code (In Terminal)", command=runCCodeTerminal)

buildBar.add_command(label="Build C Code", command=buildCCode)

helpBar.add_command(label="About")
helpBar.add_command(label="Documentation")
helpBar.add_command(label="Report a Bug")

menuBar.add_cascade(label="File", menu=fileBar)
menuBar.add_cascade(label="Run", menu=runBar)
menuBar.add_cascade(label="Build", menu=buildBar)
menuBar.add_cascade(label="Help", menu=helpBar)

window.config(menu=menuBar)



# File Explorer Area
fileExplorerArea = Frame(window, width=200, height=400, relief=GROOVE, borderwidth=2, bg="gray35")
fileExplorerArea.pack(side=LEFT, fill=Y)

treestyle = ttk.Style()
treestyle.configure("Treeview", background="gray35", foreground="white", fieldbackground="gray35")

treeview = ttk.Treeview(fileExplorerArea)
treeview.pack(fill=BOTH, expand=True)

# TODO: Troubleshoot Subfolder Files Not Opening
def on_treeview_double_click(event):
    item_id = treeview.focus()
    if item_id:
        file_path = treeview.item(item_id, "text")

        #check if the item is in a subfolder
        parent_id = treeview.parent(item_id)
        if parent_id:
            parent_path = treeview.item(parent_id, "text")
            file_path = str(Path(parent_path) / file_path)
        full_path = Path(currentProjectPath) / file_path
        if full_path.is_file():
            with open(full_path, "r") as file:
                code = file.read()
                editorArea.delete("1.0", END)
                editorArea.insert("1.0", code)
                global currentOpenFile
                currentOpenFile = str(full_path)
treeview.bind("<Double-1>", on_treeview_double_click)


# Text Editor Area
editorArea = Text(bg="gray35", fg="white", wrap = NONE)
editorArea.pack(fill=BOTH, expand=True)

# Output Area
outputArea = Text(height=10, bg="gray25", fg="white")
outputArea.pack(fill=X)


# Final Setup
ico = PhotoImage(file="Icon.png")
window.iconphoto(False, ico)
window.configure(background="gray35")

window.bind("<Control-s>", lambda event: save())
window.bind("<Control-Shift-s>", lambda event: saveAs())
window.bind("<Control-o>", lambda event: openFile())
window.bind("<Control-p>", lambda event: openFolder())
window.bind("<Control-n>", lambda event: newFile())

window.bind("<F5>", lambda event: runPythonCode())
window.bind("<F6>", lambda event: runCCode())

window.mainloop()

