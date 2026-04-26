from tkinter import *
from tkinter import messagebox, ttk
from datetime import datetime
from dateutil.relativedelta import relativedelta
from tkcalendar import DateEntry
from PIL import Image, ImageTk
import mysql.connector
import re


from utils_sms import send_sms, format_number

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="library_db"
    )


def open_members(root):
    win = Toplevel(root)
    win.title("Library Members Module")
    win.geometry("800x600")
    win.grab_set()


    bg_img = Image.open(r"D:\library_system\images\mem.jpg")
    bg_img = bg_img.resize((800, 600))
    bg_photo = ImageTk.PhotoImage(bg_img)

    bg_label = Label(win, image=bg_photo)
    bg_label.image = bg_photo
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    Label(win, text="👤 Library Members Module", font=("Arial", 16, "bold"),
          bg="#3399ff", fg="white", pady=10).pack(fill="x")

    Button(win, text="➕ Add / Manage Members", width=30, bg="#cce6ff",
           font=("Arial", 11, "bold"), command=lambda: member_entry(win)).pack(pady=40)
    Button(win, text="📋 View All Members", width=30, bg="#ffcccb",
           font=("Arial", 11, "bold"), command=lambda: members_list(win)).pack(pady=10)


def member_entry(master):
    win = Toplevel(master)
    win.title("Library Members Form")
    win.geometry("900x650")
    win.grab_set()


    bg_img = Image.open(r"D:\library_system\images\mem.jpg")
    bg_img = bg_img.resize((900, 650))
    bg_photo = ImageTk.PhotoImage(bg_img)

    bg_label = Label(win, image=bg_photo)
    bg_label.image = bg_photo
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    f1 = ("Arial", 11)

    Label(win, text="👤 Library Members Entry Form", font=("Arial", 16, "bold"),
          bg="#3399ff", fg="white", pady=10).pack(fill="x")


    Label(win, text="Member ID", font=f1, bg="#e6f2ff").place(x=70, y=100)
    txtmid = Entry(win, font=f1, bd=3)
    txtmid.place(x=250, y=100, width=250)

    Label(win, text="Name", font=f1, bg="#e6f2ff").place(x=70, y=140)
    txtname = Entry(win, font=f1, bd=3)
    txtname.place(x=250, y=140, width=250)

    Label(win, text="Gender", font=f1, bg="#e6f2ff").place(x=70, y=180)
    cbogender = ttk.Combobox(win, values=["Male", "Female", "Other"], state="readonly", font=f1)
    cbogender.place(x=250, y=180, width=250)

    Label(win, text="DOB", font=f1, bg="#e6f2ff").place(x=70, y=220)
    dobentry = DateEntry(win, width=20, date_pattern="yyyy-mm-dd",
                         background="darkblue", foreground="white", font=f1)
    dobentry.place(x=250, y=220, width=250)

    Label(win, text="Age", font=f1, bg="#e6f2ff").place(x=70, y=260)
    txtage = Entry(win, font=f1, bd=3, state="readonly")
    txtage.place(x=250, y=260, width=250)

    Label(win, text="Address", font=f1, bg="#e6f2ff").place(x=70, y=300)
    txtadd = Entry(win, font=f1, bd=3)
    txtadd.place(x=250, y=300, width=250)

    Label(win, text="City", font=f1, bg="#e6f2ff").place(x=70, y=340)
    txtcity = Entry(win, font=f1, bd=3)
    txtcity.place(x=250, y=340, width=250)

    Label(win, text="Contact", font=f1, bg="#e6f2ff").place(x=70, y=380)
    txtcontact = Entry(win, font=f1, bd=3)
    txtcontact.place(x=250, y=380, width=250)

    Label(win, text="Email", font=f1, bg="#e6f2ff").place(x=70, y=420)
    txtemail = Entry(win, font=f1, bd=3)
    txtemail.place(x=250, y=420, width=250)

    fields = {
        "mid": txtmid,
        "name": txtname,
        "gender": cbogender,
        "dob": dobentry,
        "age": txtage,
        "address": txtadd,
        "city": txtcity,
        "contact": txtcontact,
        "email": txtemail
    }


    def calc_age():
        dob = dobentry.get_date()
        age = relativedelta(datetime.today(), dob).years
        txtage.config(state="normal")
        txtage.delete(0, END)
        txtage.insert(0, str(age))
        txtage.config(state="readonly")

    dobentry.bind("<<DateEntrySelected>>", lambda e: calc_age())

    def is_form_filled():
        for f in fields.values():
            if isinstance(f, Entry) and not f.get().strip():
                return False
            if isinstance(f, ttk.Combobox) and not f.get().strip():
                return False
        # Email validation
        email = txtemail.get().strip()
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return False
        return True


    def add_new():
        for f in fields.values():
            if isinstance(f, Entry):
                f.config(state="normal")
                f.delete(0, END)
            elif isinstance(f, ttk.Combobox):
                f.set("")
        txtage.config(state="readonly")
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT IFNULL(MAX(mid),0)+1 FROM members")
            new_id = cur.fetchone()[0]
            txtmid.insert(0, str(new_id))
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close()
            conn.close()


    def save_member():
        if not is_form_filled():
            messagebox.showwarning("Validation", "Please fill all fields with valid email!")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO members(mid, name, gender, dob, Age, Address, City, Contact, email)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                txtmid.get(), txtname.get(), cbogender.get(), dobentry.get_date(),
                txtage.get(), txtadd.get(), txtcity.get(), txtcontact.get(), txtemail.get()
            ))
            conn.commit()


            try:
                phone_number = format_number(txtcontact.get())
                message = f"Hello {txtname.get()}, you are now registered as a library member. Your Member ID is {txtmid.get()}."
                send_sms(phone_number, message)
            except:
                pass

            messagebox.showinfo("Saved", "Member saved successfully ✅")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close()
            conn.close()


    def search_member():
        mid = txtmid.get().strip()
        if not mid:
            messagebox.showwarning("Validation", "Enter Member ID to search")
            return
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM members WHERE mid=%s", (mid,))
            member = cur.fetchone()
            if member:
                txtmid.delete(0, END); txtmid.insert(0, member["mid"])
                txtname.delete(0, END); txtname.insert(0, member["name"])
                cbogender.set(member["gender"])
                dobentry.set_date(member["dob"])
                txtage.config(state="normal"); txtage.delete(0, END); txtage.insert(0, member["Age"]); txtage.config(state="readonly")
                txtadd.delete(0, END); txtadd.insert(0, member["Address"])
                txtcity.delete(0, END); txtcity.insert(0, member["City"])
                txtcontact.delete(0, END); txtcontact.insert(0, member["Contact"])
                txtemail.delete(0, END); txtemail.insert(0, member["email"])
            else:
                messagebox.showinfo("Not found", "Member not found")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close()
            conn.close()


    def update_member():
        if not is_form_filled():
            messagebox.showwarning("Validation", "Fill all fields correctly before updating!")
            return
        mid = txtmid.get().strip()
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                UPDATE members SET name=%s, gender=%s, dob=%s, Age=%s, Address=%s, City=%s, Contact=%s, email=%s
                WHERE mid=%s
            """, (
                txtname.get(), cbogender.get(), dobentry.get_date(), txtage.get(),
                txtadd.get(), txtcity.get(), txtcontact.get(), txtemail.get(), mid
            ))
            conn.commit()


            try:
                phone_number = format_number(txtcontact.get())
                message = f"Hello {txtname.get()}, your library membership details have been updated."
                send_sms(phone_number, message)
            except:
                pass

            messagebox.showinfo("Updated", "Member updated successfully ✅")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close()
            conn.close()

    def delete_member():
        if not is_form_filled():
            messagebox.showwarning("Validation", "Fill all fields correctly before deleting!")
            return
        mid = txtmid.get().strip()
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM members WHERE mid=%s", (mid,))
            conn.commit()
            messagebox.showinfo("Deleted", "Member deleted successfully ✅")

            # Clear form
            for f in fields.values():
                if isinstance(f, Entry):
                    f.config(state="normal")
                    f.delete(0, END)
                elif isinstance(f, ttk.Combobox):
                    f.set("")
            txtage.config(state="readonly")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            cur.close()
            conn.close()


    btns = [
        ("Add", add_new),
        ("Save", save_member),
        ("Search", search_member),
        ("Update", update_member),
        ("Delete", delete_member),
        ("Exit", win.destroy)
    ]

    x = 100; y = 500
    for text, cmd in btns:
        Button(win, text=text, width=12, font=f1, bg="#cce6ff", command=cmd).place(x=x, y=y)
        x += 130



def members_list(master):
    win = Toplevel(master)
    win.title("All Library Members")
    win.geometry("900x500")
    win.grab_set()


    columns = ("mid", "name", "gender", "dob", "age", "address", "city", "contact", "email")
    tree = ttk.Treeview(win, columns=columns, show="headings")
    tree.pack(fill="both", expand=True)

    for col in columns:
        tree.heading(col, text=col.capitalize())
        tree.column(col, anchor=CENTER, width=100)


    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM members ORDER BY mid")
        members = cur.fetchall()
        for m in members:
            tree.insert("", END, values=(
                m["mid"], m["name"], m["gender"], m["dob"], m["Age"],
                m["Address"], m["City"], m["Contact"], m["email"]
            ))
    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    root = Tk()
    root.title("Library Management System")
    root.geometry("400x250")
    Button(root, text="Open Members Module", font=("Arial", 14), command=lambda: open_members(root)).pack(pady=50)
    root.mainloop()
