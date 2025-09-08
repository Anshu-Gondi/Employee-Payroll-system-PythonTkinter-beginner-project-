# Employee Payroll Management System - Tkinter + SQLite

import sqlite3
from tkinter import *
import tkinter.ttk as ttk
import tkinter.messagebox as mb
import tkinter.simpledialog as sd

# --------------------- Database ---------------------
connector = sqlite3.connect('Payroll.db')
cursor = connector.cursor()
connector.execute('''
CREATE TABLE IF NOT EXISTS Payroll (
    EMP_NAME TEXT,
    EMP_ID TEXT PRIMARY KEY NOT NULL,
    POSITION TEXT,
    SALARY REAL,
    PAYMENT_STATUS TEXT,
    PAY_DATE TEXT
)
''')

# --------------------- Helpers ---------------------
def ask_pay_date():
    """Prompt for pay date when marking Paid"""
    date = sd.askstring('Pay Date', "Enter the pay date (e.g., 2025-09-03):\t\t\t")
    return date if date else 'N/A'

def display_records():
    """Show all records in the Treeview"""
    tree.delete(*tree.get_children())
    for row in connector.execute("SELECT * FROM Payroll"):
        tree.insert('', END, values=row)

def clear_fields():
    """Reset form fields"""
    emp_name.set('')
    emp_id.set('')
    position.set('')
    salary.set('')
    payment_status.set('Unpaid')
    pay_date.set('N/A')
    emp_id_entry.config(state='normal')

    try:
        tree.selection_remove(tree.selection()[0])
    except:
        pass

def clear_and_display():
    clear_fields()
    display_records()

def validate_inputs(require_unique_id=True):
    """Check that all inputs are valid before inserting/updating"""
    if not emp_name.get().strip():
        mb.showerror('Missing', 'Employee name is required.')
        return False
    if not emp_id.get().strip():
        mb.showerror('Missing', 'Employee ID is required.')
        return False
    if not position.get().strip():
        mb.showerror('Missing', 'Position is required.')
        return False
    try:
        sal = float(salary.get())
        if sal < 0:
            raise ValueError
    except:
        mb.showerror('Invalid', 'Salary must be a non-negative number.')
        return False
    if require_unique_id:
        cur = connector.execute('SELECT 1 FROM Payroll WHERE EMP_ID=?', (emp_id.get().strip(),))
        if cur.fetchone():
            mb.showerror('Duplicate ID', 'This Employee ID already exists.')
            return False
    return True

# --------------------- CRUD Actions ---------------------
def add_record():
    if not validate_inputs(require_unique_id=True):
        return

    if payment_status.get() == 'Paid':
        pay_date.set(ask_pay_date())
    else:
        pay_date.set('N/A')

    surety = mb.askyesno('Confirm Add',
                         'Add this employee to payroll?\n(Note: Employee ID cannot be changed later.)')
    if not surety:
        return

    try:
        connector.execute(
            'INSERT INTO Payroll (EMP_NAME, EMP_ID, POSITION, SALARY, PAYMENT_STATUS, PAY_DATE) VALUES (?, ?, ?, ?, ?, ?)',
            (emp_name.get().strip(), emp_id.get().strip(), position.get().strip(),
             float(salary.get()), payment_status.get(), pay_date.get())
        )
        connector.commit()
        clear_and_display()
        mb.showinfo('Added', 'Employee record added successfully.')
    except sqlite3.IntegrityError:
        mb.showerror('Duplicate ID', 'This Employee ID is already in use.')

def view_record():
    if not tree.focus():
        mb.showerror('Select a row', 'Please select a record in the table first.')
        return
    item = tree.focus()
    values = tree.item(item)['values']
    emp_name.set(values[0])
    emp_id.set(values[1])
    position.set(values[2])
    salary.set(values[3])
    payment_status.set(values[4])
    pay_date.set(values[5])

def update_record():
    if not tree.focus():
        mb.showerror('Select a row', 'Please select a record first.')
        return

    view_record()
    emp_id_entry.config(state='disabled')
    clear_btn.config(state='disabled')

    def do_update():
        if not validate_inputs(require_unique_id=False):
            return

        if payment_status.get() == 'Paid':
            if pay_date.get() in ('', 'N/A'):
                pay_date.set(ask_pay_date())
        else:
            pay_date.set('N/A')

        connector.execute(
            'UPDATE Payroll SET EMP_NAME=?, POSITION=?, SALARY=?, PAYMENT_STATUS=?, PAY_DATE=? WHERE EMP_ID=?',
            (emp_name.get().strip(), position.get().strip(), float(salary.get()),
             payment_status.get(), pay_date.get(), emp_id.get().strip())
        )
        connector.commit()
        clear_and_display()
        emp_id_entry.config(state='normal')
        clear_btn.config(state='normal')
        edit_btn.destroy()
        mb.showinfo('Updated', 'Employee record updated successfully.')

    # prevent duplicate "Update" button
    global edit_btn
    try:
        edit_btn.destroy()
    except:
        pass

    edit_btn = Button(left_frame, text='Confirm Update', font=btn_font, bg=btn_hlb_bg,
                      width=20, command=do_update)
    edit_btn.place(x=50, y=530)

def remove_record():
    if not tree.selection():
        mb.showerror('Error', 'Please select a record to delete.')
        return

    item = tree.focus()
    values = tree.item(item)['values']
    empid = values[1]

    if mb.askyesno('Confirm Delete', f'Delete employee with ID: {empid}?'):
        connector.execute('DELETE FROM Payroll WHERE EMP_ID=?', (empid,))
        connector.commit()
        tree.delete(item)
        clear_and_display()
        mb.showinfo('Deleted', 'Record deleted successfully.')

def delete_all():
    if mb.askyesno('Confirm', 'Delete ALL payroll records?\nThis cannot be undone.'):
        cursor.execute('DELETE FROM Payroll')
        connector.commit()
        clear_and_display()

def change_payment_status():
    if not tree.selection():
        mb.showerror('Error', 'Please select an employee.')
        return

    item = tree.focus()
    values = tree.item(item)['values']
    empid = values[1]
    current = values[4]

    if current == 'Paid':
        if mb.askyesno('Confirm', 'Mark this employee as Unpaid?'):
            connector.execute('UPDATE Payroll SET PAYMENT_STATUS=?, PAY_DATE=? WHERE EMP_ID=?',
                              ('Unpaid', 'N/A', empid))
            connector.commit()
    else:
        if mb.askyesno('Confirm', 'Mark this employee as Paid?'):
            pd = ask_pay_date()
            connector.execute('UPDATE Payroll SET PAYMENT_STATUS=?, PAY_DATE=? WHERE EMP_ID=?',
                              ('Paid', pd, empid))
            connector.commit()

    clear_and_display()

# --------------------- UI Setup ---------------------
lf_bg = "#eea2ea"
rtf_bg = "#3ef84d"
rbf_bg = "#4deaf5"
btn_hlb_bg = "#e7fd21"
title_bg = "#ffa500"

lbl_font = ('Georgia', 13)
entry_font = ('Times New Roman', 12)
btn_font = ('Gill Sans MT', 13)

root = Tk()
root.title('Employee Payroll Management')
root.geometry('1080x620')
root.resizable(0, 0)

Label(root, text="Employee Payroll Management", font=('Noto Sans CJK TC', 16, 'bold'),
      bg=title_bg, fg='black').pack(side=TOP, fill=X)

# Tk variables
emp_name = StringVar()
emp_id = StringVar()
position = StringVar()
salary = StringVar()
payment_status = StringVar(value='Unpaid')
pay_date = StringVar(value='N/A')

# Frames
left_frame = Frame(root, bg=lf_bg)
left_frame.place(x=0, y=30, relwidth=0.32, relheight=0.96)

RT_frame = Frame(root, bg=rtf_bg)
RT_frame.place(relx=0.32, y=30, relheight=0.22, relwidth=0.68)

RB_frame = Frame(root)
RB_frame.place(relx=0.32, rely=0.25, relheight=0.75, relwidth=0.68)

# Left Frame controls
Label(left_frame, text='Employee Name', bg=lf_bg, font=lbl_font).place(x=80, y=20)
Entry(left_frame, width=27, font=entry_font, textvariable=emp_name).place(x=40, y=48)

Label(left_frame, text='Employee ID', bg=lf_bg, font=lbl_font).place(x=95, y=92)
emp_id_entry = Entry(left_frame, width=27, font=entry_font, textvariable=emp_id)
emp_id_entry.place(x=40, y=120)

Label(left_frame, text='Position', bg=lf_bg, font=lbl_font).place(x=115, y=164)
Entry(left_frame, width=27, font=entry_font, textvariable=position).place(x=40, y=192)

Label(left_frame, text='Salary', bg=lf_bg, font=lbl_font).place(x=125, y=236)
Entry(left_frame, width=27, font=entry_font, textvariable=salary).place(x=40, y=264)

Label(left_frame, text='Payment Status', bg=lf_bg, font=lbl_font).place(x=90, y=308)
dd = OptionMenu(left_frame, payment_status, *['Unpaid', 'Paid'])
dd.configure(font=entry_font, width=12)
dd.place(x=90, y=336)

Label(left_frame, text='Pay Date', bg=lf_bg, font=lbl_font).place(x=125, y=380)
Entry(left_frame, width=27, font=entry_font, textvariable=pay_date, state='readonly').place(x=40, y=408)

Button(left_frame, text='Add new record', font=btn_font, bg=btn_hlb_bg,
       width=20, command=add_record).place(x=50, y=460)
clear_btn = Button(left_frame, text='Clear fields', font=btn_font, bg=btn_hlb_bg,
                   width=20, command=clear_fields)
clear_btn.place(x=50, y=500)

# Right Top Frame controls
Button(RT_frame, text='Delete record', font=btn_font, bg=btn_hlb_bg, width=17,
       command=remove_record).place(x=10, y=30)
Button(RT_frame, text='Delete all', font=btn_font, bg=btn_hlb_bg, width=17,
       command=delete_all).place(x=190, y=30)
Button(RT_frame, text='Update details', font=btn_font, bg=btn_hlb_bg, width=17,
       command=update_record).place(x=370, y=30)
Button(RT_frame, text='Toggle Paid/Unpaid', font=btn_font, bg=btn_hlb_bg, width=19,
       command=change_payment_status).place(x=550, y=30)

# Right Bottom Frame - Table
Label(RB_frame, text='PAYROLL RECORDS', bg=rbf_bg,
      font=('Noto Sans CJK TC', 15, 'bold')).pack(side=TOP, fill=X)

cols = ('Employee Name', 'Employee ID', 'Position', 'Salary', 'Payment Status', 'Pay Date')
tree = ttk.Treeview(RB_frame, selectmode=BROWSE, columns=cols, show='headings')

xscroll = Scrollbar(RB_frame, orient=HORIZONTAL, command=tree.xview)
yscroll = Scrollbar(RB_frame, orient=VERTICAL, command=tree.yview)
tree.configure(xscrollcommand=xscroll.set, yscrollcommand=yscroll.set)

xscroll.pack(side=BOTTOM, fill=X)
yscroll.pack(side=RIGHT, fill=Y)

for c in cols:
    tree.heading(c, text=c, anchor=CENTER)

tree.column('Employee Name', width=200, anchor=CENTER)
tree.column('Employee ID', width=120, anchor=CENTER)
tree.column('Position', width=150, anchor=CENTER)
tree.column('Salary', width=110, anchor=CENTER)
tree.column('Payment Status', width=120, anchor=CENTER)
tree.column('Pay Date', width=130, anchor=CENTER)

tree.pack(fill=BOTH, expand=True, padx=5, pady=5)

# Boot
clear_and_display()
root.mainloop()
