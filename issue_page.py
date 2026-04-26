from tkinter import *
from tkinter import messagebox, ttk
import mysql.connector
from datetime import datetime
from PIL import Image, ImageTk
from utils_sms import send_sms, format_number


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="library_db"
    )


def open_issue(root):
    win = Toplevel(root)
    win.title("Issue Book")
    win.geometry("800x500")
    win.grab_set()

    # ---------- Background Image ----------
    try:
        bg_img = Image.open(r"D:\library_system\images\issue.jpg")  # Use your image path
        bg_img = bg_img.resize((800, 500))
        bg_photo = ImageTk.PhotoImage(bg_img)
        bg_label = Label(win, image=bg_photo)
        bg_label.image = bg_photo
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    except Exception as e:
        Label(win, text=f"Image Load Error: {e}", fg="red").pack()

    f1 = ("Arial", 11)

    # Heading
    Label(win, text="➡ Issue Book", font=("Arial", 16, "bold"),
          bg="#ff6699", fg="white", pady=10).pack(fill="x")

    # Member dropdown
    Label(win, text="Select Member:", font=f1, bg="#fff0f5").place(x=80, y=120)
    cb_member = ttk.Combobox(win, width=40, state="readonly", font=f1)
    cb_member.place(x=250, y=120)

    # Book dropdown
    Label(win, text="Select Book:", font=f1, bg="#fff0f5").place(x=80, y=170)
    cb_book = ttk.Combobox(win, width=40, state="readonly", font=f1)
    cb_book.place(x=250, y=170)

    # Load members & books
    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT mid, name FROM members")
        members = cur.fetchall()
        cb_member["values"] = [f"{m[0]} - {m[1]}" for m in members]

        cur.execute("SELECT id, title, author, quantity FROM books WHERE quantity > 0")
        books = cur.fetchall()
        cb_book["values"] = [f"{b[0]} - {b[1]} ({b[2]}) [Qty: {b[3]}]" for b in books]
    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        cur.close(); conn.close()

    def issue_book():
        if not cb_member.get() or not cb_book.get():
            return messagebox.showwarning("Validation", "Select both member and book")

        mid = cb_member.get().split(" - ")[0]
        bid = cb_book.get().split(" - ")[0]

        try:
            conn = get_connection(); cur = conn.cursor()

            # Insert into issue table
            cur.execute("""
                INSERT INTO issue (member_id, book_id, issue_date)
                VALUES (%s, %s, %s)
            """, (mid, bid, datetime.today().strftime("%Y-%m-%d")))
            conn.commit()

            # Decrease book quantity
            cur.execute("UPDATE books SET quantity = quantity - 1 WHERE id=%s", (bid,))
            conn.commit()

            # Fetch member phone and book title
            cur.execute("SELECT contact, name FROM members WHERE mid=%s", (mid,))
            m = cur.fetchone()
            cur.execute("SELECT title FROM books WHERE id=%s", (bid,))
            b = cur.fetchone()

            # Send SMS
            if m and m[0]:
                to_number = format_number(m[0])
                send_sms(to_number,
                         f"Hello {m[1]}, your book '{b[0]}' has been issued on {datetime.today().strftime('%Y-%m-%d')}.")

            messagebox.showinfo("Issued", "Book issued successfully ✅")
            win.destroy()

        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close(); conn.close()

    # Buttons
    Button(win, text="Issue", width=12, bg="#99ccff", font=f1, command=issue_book).place(x=250, y=250)
    Button(win, text="Exit", width=12, bg="#ff9999", font=f1, command=win.destroy).place(x=370, y=250)
