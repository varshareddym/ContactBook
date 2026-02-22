from tkinter import *
from tkinter import messagebox
import json
import os
import webbrowser
from tkinter import filedialog
import csv

# Initialize window
root = Tk()
root.geometry('820x600')
root.config(bg="#ece9f7")
root.title('Contact Book')
root.resizable(0, 0)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_name = os.path.join(BASE_DIR, "contactbook.json")
# Load contacts from file
if os.path.exists(file_name):
    try:
        with open(file_name, "r") as f:
            contactlist = json.load(f)
    except:
        contactlist = []
else:
    contactlist = []

current_index = None

Name = StringVar()
Number = StringVar()

search_var = StringVar()

# ================= LISTBOX FRAME ==================

frame = Frame(root, bg="#e4dff7")
frame.place(x=520, y=20, height=440)

contacts_title = Label(
    frame,
    text="Contacts (0)",
    font=("Segoe UI", 14, "bold"),
    bg="#e4dff7"
)
contacts_title.pack(pady=5)

Entry(frame,
      textvariable=search_var,
      font=("Segoe UI", 11),
      width=22).pack(pady=5)

scroll = Scrollbar(frame, orient=VERTICAL)
select = Listbox(
    frame,
    yscrollcommand=scroll.set,
    font=('Segoe UI', 14),
    bg="#FFF8F8",
    width=22,
    height=19,
    borderwidth=2,
    relief="solid"
)
scroll.config(command=select.yview)
scroll.pack(side=RIGHT, fill=Y)
select.pack(side=LEFT, fill=BOTH)

# EMPTY SPACE BELOW LISTBOX 
bottom_space = Frame(frame, height=160, bg="#e4dff7")
bottom_space.pack(fill="x")

bottom_btn_frame = Frame(root, bg="#ece9f7")
bottom_btn_frame.place(x=520, y=470, width=280, height=80)
bottom_btn_frame.grid_columnconfigure(0, weight=1)
bottom_btn_frame.grid_columnconfigure(1, weight=1)

# ================= FUNCTIONS ==================

def ShowContact(event):
    global current_index

    if not select.curselection():
        return

    selected_name = select.get(select.curselection())

    for i, contact in enumerate(contactlist):
        if contact[0] == selected_name:
            current_index = i
            Name.set(contact[0])
            Number.set(contact[1])
            break

select.bind("<<ListboxSelect>>", ShowContact)

def Selected():
    if len(select.curselection()) == 0:
        messagebox.showerror("Error", "Please Select the Name")
    else:
        return int(select.curselection()[0])

def AddContact():
    name = Name.get().strip()
    number = Number.get().strip()

    if name == "" or number == "":
        messagebox.showerror("Error", "Please fill all fields")
        return

    if not number.isdigit() or len(number) != 10:
        messagebox.showerror("Error", "Phone number must be 10 digits")
        return

    # Check duplicates (name + phone)
    for contact in contactlist:
        if contact[0].lower() == name.lower():
            messagebox.showerror("Error", "Contact name already exists")
            return
        if contact[1] == number:
            messagebox.showerror("Error", "Phone number already exists")
            return

    contactlist.append([name, number])
    contactlist.sort(key=lambda x: x[0].lower())
    SaveContacts()
    Select_set()
    EntryReset()
    select.selection_clear(0, END)
    current_index = None
    messagebox.showinfo("Success", "Contact Added Successfully")

def UpdateDetail():
    global current_index

    if current_index is None:
        messagebox.showerror("Error", "Please select a contact to edit")
        return

    name = Name.get().strip()
    number = Number.get().strip()

    if name == "" or number == "":
        messagebox.showerror("Error", "Fields cannot be empty")
        return

    if not number.isdigit() or len(number) != 10:
        messagebox.showerror("Error", "Phone number must be 10 digits")
        return

    old_name, old_number = contactlist[current_index]

    # Check if no changes were made
    if name == old_name and number == old_number:
        messagebox.showinfo("No Changes", "No changes were detected.")
        EntryReset()
        return

    # Check duplicate name (excluding current contact)
    for i, contact in enumerate(contactlist):
        if i != current_index:
            if contact[0].lower() == name.lower():
                messagebox.showerror("Error", "Contact name already exists")
                return
            if contact[1] == number:
                messagebox.showerror("Error", "Phone number already exists")
                return

    # Update contact
    contactlist[current_index] = [name, number]
    contactlist.sort(key=lambda x: x[0].lower())

    SaveContacts()
    Select_set()
    EntryReset()
    current_index = None

    messagebox.showinfo("Success", "Contact Updated") 

def EntryReset():
    global current_index

    Name.set('')
    Number.set('')

    # clear listbox selection
    select.selection_clear(0, END)

    # reset index
    current_index = None

def SearchContact(*args):
    Select_set()

search_var.trace_add("write", SearchContact)

def Delete_Entry():
    if not select.curselection():
        messagebox.showerror("Error", "Select a contact first")
        return

    result = messagebox.askyesno("Confirmation", "Delete this contact?")
    if not result:
        return

    selected_name = select.get(select.curselection())

    for i, contact in enumerate(contactlist):
        if contact[0] == selected_name:
            del contactlist[i]
            break

    SaveContacts()
    Select_set()
    EntryReset()

def OpenWhatsApp():

    entered_name = Name.get().strip()
    entered_number = Number.get().strip()

    # nothing typed
    if entered_name == "":
        messagebox.showerror("Error", "Select a contact first")
        return

    # search in saved contacts
    for name, saved_number in contactlist:
        if name.lower() == entered_name.lower():

            # number must match saved one
            if entered_number != saved_number:
                messagebox.showerror(
                    "Error",
                    "Number changed but not saved.\nClick EDIT first."
                )
                return

            webbrowser.open(f"https://wa.me/91{saved_number}")
            return

    # name not found in saved list
    messagebox.showerror("Error", "Contact is not saved")

# def VIEW():
#     NAME, PHONE = contactlist[Selected()]
#     Name.set(NAME)
#     Number.set(PHONE)

# def UpdateCount():
#     contacts_title.config(
#         text=f"Contacts ({len(contactlist)})"
#     )

def EXIT():
    if messagebox.askyesno("Exit", "Close Contact Book?"):
        root.destroy()

def ExportJSON():
    file_path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON files", "*.json")]
    )

    if not file_path:
        return

    with open(file_path, "w") as f:
        json.dump(contactlist, f, indent=4)

    messagebox.showinfo("Success", "Contacts exported successfully")

def ExportCSV():
    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )

    if not file_path:
        return

    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Phone"])

        for contact in contactlist:
            writer.writerow(contact)

    messagebox.showinfo("Success", "CSV exported successfully")

def ImportContacts():
    global contactlist

    file_path = filedialog.askopenfilename(
        filetypes=[("JSON files", "*.json"), ("CSV files", "*.csv")]
    )

    if not file_path:
        return

    try:
        new_data = []

        # ---------- LOAD FILE ----------
        if file_path.endswith(".json"):
            with open(file_path, "r") as f:
                new_data = json.load(f)

        elif file_path.endswith(".csv"):
            with open(file_path, "r") as f:
                reader = csv.reader(f)
                next(reader)  # skip header
                for row in reader:
                    if len(row) >= 2:
                        new_data.append([row[0].strip(), row[1].strip()])

        # ---------- MERGE WITHOUT DUPLICATES ----------
        existing_names = [c[0].lower() for c in contactlist]
        existing_numbers = [c[1] for c in contactlist]

        added_count = 0

        for name, number in new_data:

            if name.lower() not in existing_names and number not in existing_numbers:
                contactlist.append([name, number])
                added_count += 1

        contactlist.sort(key=lambda x: x[0].lower())

        SaveContacts()
        Select_set()

        if added_count == 0:
            messagebox.showinfo("No New Contacts", "All contacts in the selected file already exist.")
        else:
            messagebox.showinfo("Import Successful", f"{added_count} new contact(s) added.")

    except Exception as e:
        messagebox.showerror("Error", "Invalid or corrupted file")

def Select_set():
    select.delete(0, END)

    keyword = search_var.get().lower()
    filtered_count = 0

    for name, phone in contactlist:
        if keyword == "" or keyword in name.lower() or keyword in phone:
            select.insert(END, name)
            filtered_count += 1

    total_count = len(contactlist)

    if keyword == "":
        contacts_title.config(text=f"Contacts ({total_count})")
    else:
        contacts_title.config(text=f"Contacts ({filtered_count} of {total_count})")

def SaveContacts():
    with open(file_name, "w") as f:
        json.dump(contactlist, f, indent=4)

Select_set()

# ================= INPUT SECTION ==================

Label(root, text="Contact Book", font=("Segoe UI", 22, "bold"), bg="#eeebfd", fg="#333").place(x=40, y=10)

Label(root, text="Name", font=("Segoe UI", 14), bg="#eeebfd").place(x=50, y=90)
Entry(root, textvariable=Name, width=30, font=("Segoe UI", 12)).place(x=180, y=92)

Label(root, text="Contact No", font=("Segoe UI", 14), bg="#eeebfd").place(x=50, y=140)
Entry(root, textvariable=Number, width=30, font=("Segoe UI", 12)).place(x=180, y=142)

# ================= BUTTONS ==================

btn_style = {
    "font": ("Segoe UI", 13, "bold"),
    "width": 12,
    "bd": 0,
    "cursor": "hand2",
    "fg" : "white"
}

outline_btn = {
    "font": ("Segoe UI", 11, "bold"),
    "width": 14,
    "bd": 1,
    "relief": "solid",
    "bg": "#f5f7fb",      # light background
    "fg": "#4a78c2",      # blue text
    "activebackground": "#e8eefc",
    "activeforeground": "#2f5fb3",
    "cursor": "hand2",
    "highlightthickness": 0
}

Button(root, text="ADD", bg="#b2b5fc", command=AddContact, **btn_style).place(x=70, y=220)
Button(root, text="EDIT", bg="#b2b5fc", command=UpdateDetail, **btn_style).place(x=70, y=270)
Button(root, text="WHATSAPP", bg="#25D366", command=OpenWhatsApp, **btn_style).place(x=70, y=320)
Button(root, text="CLEAR", bg="#83d9e0", command=EntryReset, **btn_style).place(x=70, y=370)
Button(root, text="DELETE", bg="#ff595e", command=Delete_Entry, **btn_style).place(x=70, y=420)

Button(root, text="EXIT", font=("Segoe UI", 16, "bold"), bg="#ff595e", fg="white", width=10, bd=0, cursor="hand2", command=EXIT).place(x=250, y=480)

# Button(root, text="Import Data",
#        command=ImportContacts,
#        **outline_btn).place(x=520, y=485)

# Button(root, text="Export JSON",
#        command=ExportJSON,
#        **outline_btn).place(x=660, y=485)

# Button(root, text="Export CSV",
#        command=ExportCSV,
#        **outline_btn).place(x=590, y=530)

Button(bottom_btn_frame,
       text="Import Data",
       command=ImportContacts,
       **outline_btn).grid(row=0, column=0, columnspan=2, pady=5)

Button(bottom_btn_frame,
       text="Export JSON",
       command=ExportJSON,
       **outline_btn).grid(row=1, column=0, padx=5, pady=5)

Button(bottom_btn_frame,
       text="Export CSV",
       command=ExportCSV,
       **outline_btn).grid(row=1, column=1, padx=5, pady=5)

root.mainloop()


