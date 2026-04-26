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


def open_return(root):
    win = Toplevel(root)
    win.title("Return Book")
    win.geometry("850x500")
    win.grab_set()


    try:
        bg_img = Image.open(r"D:\library_system\images\return.jpg")  # Use your image path
        bg_img = bg_img.resize((850, 500))
        bg_photo = ImageTk.PhotoImage(bg_img)
        bg_label = Label(win, image=bg_photo)
        bg_label.image = bg_photo
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    except Exception as e:
        Label(win, text=f"Image Load Error: {e}", fg="red").pack()

    f1 = ("Arial", 11)


    Label(win, text="⬅ Return Book", font=("Arial", 16, "bold"),
          bg="#339966", fg="white", pady=10).pack(fill="x")


    Label(win, text="Select Issue:", font=f1, bg="#f0fff0").place(x=80, y=120)
    cb_issue = ttk.Combobox(win, width=60, state="readonly", font=f1)
    cb_issue.place(x=250, y=120)


    try:
        conn = get_connection(); cur = conn.cursor()
        cur.execute("""
            SELECT i.id, m.name, b.title, i.issue_date
            FROM issue i
            JOIN members m ON i.member_id = m.mid
            JOIN books b ON i.book_id = b.id
            WHERE i.return_date IS NULL
        """)
        issues = cur.fetchall()
        cb_issue["values"] = [f"{i[0]} - {i[1]} | {i[2]} (Issued: {i[3]})" for i in issues]
    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        cur.close(); conn.close()

    def return_book():
        if not cb_issue.get():
            return messagebox.showwarning("Validation", "Select an issue record")

        iid = cb_issue.get().split(" - ")[0]

        try:
            conn = get_connection(); cur = conn.cursor(dictionary=True)

            # Fetch issue details
            cur.execute("""
                SELECT i.book_id, i.member_id, m.name AS member_name, m.Contact, b.title
                FROM issue i
                JOIN members m ON i.member_id = m.mid
                JOIN books b ON i.book_id = b.id
                WHERE i.id=%s
            """, (iid,))
            issue = cur.fetchone()

            if not issue:
                return messagebox.showinfo("Not Found", "Issue not found")

            # Update issue
            cur.execute("UPDATE issue SET return_date=%s WHERE id=%s",
                        (datetime.today().strftime("%Y-%m-%d"), iid))
            conn.commit()

            # Increase book quantity
            cur.execute("UPDATE books SET quantity = quantity + 1 WHERE id=%s", (issue["book_id"],))
            conn.commit()

            # Send SMS
            if issue["Contact"]:
                to_number = format_number(issue["Contact"])
                send_sms(to_number,
                         f"Hello {issue['member_name']}, your book '{issue['title']}' "
                         f"(Issue ID {iid}) has been returned on {datetime.today().strftime('%Y-%m-%d')}.")

            messagebox.showinfo("Returned", "Book returned successfully ✅")
            win.destroy()

        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close(); conn.close()

    # Buttons
    Button(win, text="Return", width=12, bg="#99ccff", font=f1, command=return_book).place(x=250, y=250)
    Button(win, text="Exit", width=12, bg="#ff9999", font=f1, command=win.destroy).place(x=370, y=250)
