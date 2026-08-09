from tkinter import *
import sqlite3


# ---------------- Database ----------------

conn = sqlite3.connect("tasks.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    completed INTEGER DEFAULT 0
)
""")

conn.commit()


# ---------------- Functions ----------------

def add_task():
    task = task_entry.get()

    if task:
        cursor.execute(
            "INSERT INTO tasks (task) VALUES (?)",
            (task,)
        )

        conn.commit()

        task_entry.delete(0, END)
        show_tasks()


def show_tasks():
    task_list.delete(0, END)

    cursor.execute("SELECT * FROM tasks")

    tasks = cursor.fetchall()

    for task in tasks:

        if task[2] == 1:
            status = "    ✓"
        else:
            status = ""

        task_list.insert(
            END,
            f"{task[0]} - {task[1]} {status}"
        )
        update_counter()


def delete_task():
    selected_task = task_list.curselection()

    if selected_task:
        task_id = task_list.get(selected_task[0]).split(" - ")[0]

        cursor.execute(
            "DELETE FROM tasks WHERE id=?",
            (task_id,)
        )

        conn.commit()
        task_entry.delete(0, END)
        show_tasks()


def select_task(event):
    selected_task = task_list.curselection()

    if selected_task:
        task = task_list.get(selected_task[0])

        task_text = task.split(" - ")[1]

        task_entry.delete(0, END)
        task_entry.insert(0, task_text)


def edit_task():
    selected_task = task_list.curselection()

    if selected_task:
        task_id = task_list.get(selected_task[0]).split(" - ")[0]

        new_task = task_entry.get()

        if new_task:
            cursor.execute(
                "UPDATE tasks SET task=? WHERE id=?",
                (new_task, task_id)
            )

            conn.commit()

            task_entry.delete(0, END)

            show_tasks()


def complete_task():
    selected_task = task_list.curselection()

    if selected_task:
        task_id = task_list.get(selected_task[0]).split(" - ")[0]

        cursor.execute(
            "UPDATE tasks SET completed=1 WHERE id=?",
            (task_id,)
        )

        conn.commit()

        show_tasks()


def search_task(event):

    task_list.delete(0, END)

    search = search_entry.get()

    cursor.execute(
        "SELECT * FROM tasks WHERE task LIKE ?",
        (f"%{search}%",)
    )

    tasks = cursor.fetchall()

    for task in tasks:

        if task[2] == 1:
            status = "    ✓"
        else:
            status = ""

        task_list.insert(
            END,
            f"{task[0]} - {task[1]} {status}"
        )


def clear_search(event):

    if search_entry.get() == "...جستجوی وظیفه":

        search_entry.delete(0, END)
        search_entry.config(fg='black', justify='center')


def restore_search(event):

    if search_entry.get() == "":

        search_entry.insert(0, "...جستجوی وظیفه")
        search_entry.config(fg='#656565', justify='right')


def update_counter():

    cursor.execute(
        "SELECT COUNT(*) FROM tasks"
    )

    total = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed=1"
    )

    completed = cursor.fetchone()[0]

    remaining = total - completed

    counter_label.config(
        text=f'''    جمع کل : {total}

    انجام شده : {completed}
       
    باقی مانده : {remaining}''')


# ---------------- Window ----------------
window = Tk()

window.title("To Do List")
window.geometry("900x800+500+100")
# window.resizable(False, False)
window.config(bg="#ffdfc1")

# ---------------- Labels ----------------

label1 = Label(window, bg="#532100")
label1.place(width=900, height=75)

task_label = Label(window, text=' : نام فعالیت', font=(
    '', 23, 'bold'), bg='#ffdfc1', fg='#532100')

task_label.place(width=320, height=40, x=600, y=100)

counter_label = Label(
    window,
    text="",
    font=("", 28, 'bold'),
    bg='#ffdfc1',
    fg='#532100'
)

counter_label.place(y=340)


# ---------------- Widgets ----------------

title = Label(
    window,
    text="فهرست وظایف",
    font=("", 31, 'bold'),
    fg='#ffdfc1',
    bg="#532100"
)

title.place(x=540, y=10)


task_entry = Entry(window, font=("", 21), justify='center')

task_entry.place(width=320, height=42, x=360, y=100)


add_button = Button(
    window,
    text="افزودن",
    font=("Arial", 21),
    command=add_task,
    fg='#ffdfc1',
    bg="#532100",
    bd=3,
    activebackground="#055f00",
    activeforeground='#ffdfc1'
)

add_button.place(x=195, y=100, width=120, height=38)

delete_button = Button(
    window,
    text="حذف کردن",
    font=("Arial", 21),
    command=delete_task,
    fg='#ffdfc1',
    bg="#532100",
    bd=3,
    activebackground="#D60000",
    activeforeground='#ffdfc1'
)

delete_button.place(x=45, y=100, width=120, height=38)

edit_button = Button(
    window,
    text="ویرایش",
    font=("Arial", 21),
    command=edit_task,
    fg='#ffdfc1',
    bg="#532100",
    bd=3,
    activeforeground="#532100"
)

edit_button.place(x=120, y=155, width=120, height=38)


complete_button = Button(
    window,
    text="انجام شد",
    font=("", 29),
    command=complete_task,
    fg='#ffdfc1',
    bg="#532100",
    bd=3,
    activeforeground="#532100"
)

complete_button.place(x=345, y=715, width=435, height=68)

scroll_bar = Scrollbar(window, orient=VERTICAL)

scroll_bar.place(x=840, y=205, width=20, height=500)

task_list = Listbox(window, font=("Arial", 28), yscrollcommand=scroll_bar.set)

task_list.place(x=280, y=205, width=560, height=500)

task_list.bind("<<ListboxSelect>>", select_task)

scroll_bar.config(command=task_list.yview)

search_entry = Entry(window, font=("Arial", 18),
                     justify='right', bg="#ffeede",  fg="#656565")

search_entry.place(x=120, y=17, width=190, height=38)

search_entry.bind("<KeyRelease>", search_task)

search_entry.insert(0, '...جستجوی وظیفه')

search_entry.bind("<FocusIn>", clear_search)

search_entry.bind("<FocusOut>", restore_search)

show_tasks()

mainloop()
