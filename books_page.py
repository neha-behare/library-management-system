from tkinter import *
from tkinter import messagebox, ttk
import mysql.connector
from PIL import Image, ImageTk

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="library_db"
    )

# ---------------- Books Main ----------------
def open_books(root):
    win = Toplevel(root)
    win.title("Library Books Module")
    win.geometry("800x600")
    win.grab_set()

    # ---------- Background Image ----------
    try:
        bg_img = Image.open(r"D:\library_system\images\books.jpg")
        bg_img = bg_img.resize((800, 600))
        bg_photo = ImageTk.PhotoImage(bg_img)
        bg_label = Label(win, image=bg_photo)
        bg_label.image = bg_photo
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    except:
        Label(win, text="📚 Library Books Module", font=("Arial", 16, "bold")).pack(pady=20)

    Label(win, text="📚 Library Books Module", font=("Arial", 16, "bold"),
          bg="#3399ff", fg="white", pady=10).pack(fill="x")

    # ---------- Buttons ----------
    Button(win, text="➕ Add / Manage Books", width=30, bg="#cce6ff",
           font=("Arial", 11, "bold"), command=lambda: book_entry(win)).pack(pady=80)
    Button(win, text="📋 View All Books", width=30, bg="#ffcccb",
           font=("Arial", 11, "bold"), command=lambda: books_list(win)).pack(pady=20)

# ---------------- Book Entry Form ----------------
def book_entry(master):
    win = Toplevel(master)
    win.title("Book Entry Form")
    win.geometry("750x600")
    win.grab_set()

    f1 = ("Arial", 11)
    labels = ["Book ID", "Title", "Author", "Publisher", "Year", "Category", "ISBN", "Quantity"]
    keys = ["id", "title", "author", "publisher", "year", "category", "isbn", "quantity"]
    fields = {}

    for i, (lab, key) in enumerate(zip(labels, keys)):
        Label(win, text=lab, font=f1, bg="#f0f5f5").place(x=70, y=50 + i * 40)
        if key in ["publisher", "category"]:
            e = ttk.Combobox(win, width=37, font=f1)
        else:
            e = Entry(win, width=40, font=f1)
        e.place(x=250, y=50 + i * 40)
        fields[key] = e

    # ---- Helper Functions ----
    def clear_form():
        for w in fields.values():
            w.delete(0, END)

    def add_new():
        clear_form()
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("SELECT IFNULL(MAX(id),0)+1 FROM books")
            nid = cur.fetchone()[0]
            fields["id"].insert(0, str(nid))
            cur.close(); conn.close()
        except:
            fields["id"].insert(0, "")

    def save_book():
        d = {k: w.get().strip() for k, w in fields.items()}
        if not d["title"] or not d["author"]:
            return messagebox.showwarning("Validation", "Title and Author are required")
        try:
            conn = get_connection(); cur = conn.cursor()
            cur.execute("""INSERT INTO books (title,author,publisher,year,category,isbn,quantity)
                        VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                        (d["title"], d["author"], d["publisher"], d["year"],
                         d["category"], d["isbn"], d["quantity"]))
            conn.commit()
            bid = cur.lastrowid
            fields["id"].delete(0, END); fields["id"].insert(0, str(bid))
            messagebox.showinfo("Saved", "Book saved ✅")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close(); conn.close()

    # ---- Buttons ----
    btns = [("Add New", add_new), ("Save", save_book), ("Exit", win.destroy)]
    for i, (txt, cmd) in enumerate(btns):
        Button(win, text=txt, width=12, font=f1, bg="#99ccff", command=cmd).place(x=100 + i * 150, y=450)

# ---------------- View All Books ----------------
def books_list(master):
    try:
        conn = get_connection(); cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM books")
        books = cur.fetchall()
        cur.close(); conn.close()

        if not books:
            return messagebox.showinfo("Info", "No books found.")

        # New window
        vw = Toplevel(master)
        vw.title("All Books")
        vw.geometry("850x400")

        keys = ["id","title","author","publisher","year","category","isbn","quantity"]
        labels = ["Book ID","Title","Author","Publisher","Year","Category","ISBN","Quantity"]

        tree = ttk.Treeview(vw, columns=keys, show="headings")
        tree.pack(fill=BOTH, expand=True)

        for key, lab in zip(keys, labels):
            tree.heading(key, text=lab)
            tree.column(key, width=100, anchor=CENTER)

        for b in books:
            tree.insert("", END, values=[b.get(k) for k in keys])
    except Exception as e:
        messagebox.showerror("Error", str(e))
