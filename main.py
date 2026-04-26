from tkinter import *
from tkinter import messagebox
import hashlib
import mysql.connector
from PIL import Image, ImageTk

# Import your modules
import members_page, books_page, issue_page, return_page

# ---------------- Database ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="library_db"
    )

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ---------------- Login ----------------
def do_login():
    uname = e_user.get().strip()
    pw = e_pass.get().strip()

    if not uname or not pw:
        messagebox.showwarning("Warning", "Enter username and password")
        return

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                (uname, hash_password(pw)))
    user = cur.fetchone()
    conn.close()

    if user:
        messagebox.showinfo("Login Successful", f"Welcome, {uname}!")
        open_dashboard(uname)
    else:
        messagebox.showerror("Error", "Invalid username or password")

# ---------------- Signup ----------------
def do_signup():
    uname = e_user.get().strip()
    pw = e_pass.get().strip()

    if not uname or not pw:
        messagebox.showwarning("Warning", "Fill both fields")
        return

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username,password) VALUES (%s,%s)",
                    (uname, hash_password(pw)))
        conn.commit()
        messagebox.showinfo("Success", "Account created! Please login.")
    except:
        messagebox.showerror("Error", "Username already exists")
    conn.close()

# ---------------- Dashboard ----------------
def open_dashboard(uname):
    login_win.destroy()
    dash = Tk()
    dash.title("Library Dashboard")
    dash.geometry("700x550")   # Bigger window for better UI
    dash.resizable(False, False)
    dash.configure(bg="#f4f4f9")

    # ---------- Header Image ----------
    try:
        img = Image.open(r"D:\library_system\images\lms.jpg")
        img = img.resize((700, 150))  # Resize for header
        header_img = ImageTk.PhotoImage(img)
        Label(dash, image=header_img, bd=0).pack()
        dash.header_img = header_img  # prevent garbage collection
    except:
        Label(dash, text="📚 Library Dashboard",
              font=("Arial", 20, "bold"), bg="#4da6ff", fg="white",
              pady=20).pack(fill=X)

    # ---------- Welcome Text ----------
    Label(dash, text=f"Welcome, {uname} 👋",
          font=("Arial", 14, "bold"), bg="#f4f4f9").pack(pady=15)

    Label(dash, text="Choose an option below:",
          font=("Arial", 12), bg="#f4f4f9").pack(pady=5)

    # ---------- Button Frame ----------
    btn_frame = Frame(dash, bg="#f4f4f9")
    btn_frame.pack(pady=20)

    style_btn = {
        "width": 20,
        "height": 2,
        "font": ("Arial", 11, "bold"),
        "relief": "raised",
        "bd": 2,
        "bg": "#4da6ff",
        "fg": "white",
        "activebackground": "#3399ff",
        "activeforeground": "white"
    }

    # 2x2 Grid Buttons
    Button(btn_frame, text="👤 Manage Members",
           command=lambda: members_page.open_members(dash), **style_btn).grid(row=0, column=0, padx=15, pady=15)

    Button(btn_frame, text="📚 Manage Books",
           command=lambda: books_page.open_books(dash), **style_btn).grid(row=0, column=1, padx=15, pady=15)

    Button(btn_frame, text="➡ Issue Book",
           command=lambda: issue_page.open_issue(dash), **style_btn).grid(row=1, column=0, padx=15, pady=15)

    Button(btn_frame, text="⬅ Return Book",
           command=lambda: return_page.open_return(dash), **style_btn).grid(row=1, column=1, padx=15, pady=15)

    # ---------- Logout ----------
    Button(dash, text="🚪 Logout",
           width=25, height=2, bg="#ff6666", fg="white",
           font=("Arial", 11, "bold"),
           activebackground="#ff4d4d", activeforeground="white",
           command=lambda: (dash.destroy(), main())).pack(pady=30)

    dash.mainloop()


# ---------------- Main Window ----------------
def main():
    global login_win, e_user, e_pass, toggle_btn, show_pw

    login_win = Tk()
    login_win.title("Library Management System")
    login_win.geometry("450x350")
    login_win.resizable(False, False)
    login_win.configure(bg="#f4f4f9")  # light background


    try:
        img = Image.open(r"D:\library_system\images\bg_library.jpg")
        img = img.resize((450, 120))
        bg = ImageTk.PhotoImage(img)
        Label(login_win, image=bg, bd=0).pack()
        login_win.bg = bg
    except:
        Label(login_win, text="📚 Library Management System",
              font=("Arial", 18, "bold"), bg="#f4f4f9").pack(pady=20)

    # ---------------- Form Frame ----------------
    form_frame = Frame(login_win, bg="#f4f4f9")
    form_frame.pack(pady=10, padx=30)

    # Username
    Label(form_frame, text="Username:", font=("Arial", 12), bg="#f4f4f9").grid(row=0, column=0, sticky=E, pady=10)
    e_user = Entry(form_frame, font=("Arial", 12), width=25)
    e_user.grid(row=0, column=1, pady=10)

    # Password with toggle
    Label(form_frame, text="Password:", font=("Arial", 12), bg="#f4f4f9").grid(row=1, column=0, sticky=E, pady=10)
    pw_frame = Frame(form_frame, bg="#f4f4f9")
    pw_frame.grid(row=1, column=1, pady=10)
    e_pass = Entry(pw_frame, show="*", font=("Arial", 12), width=22)
    e_pass.pack(side=LEFT, fill=X, expand=True)

    show_pw = [False]
    def toggle_pw():
        if show_pw[0]:
            e_pass.config(show="*")
            toggle_btn.config(text="👁️")
            show_pw[0] = False
        else:
            e_pass.config(show="")
            toggle_btn.config(text="🙈")
            show_pw[0] = True

    toggle_btn = Button(pw_frame, text="👁️", width=3, command=toggle_pw)
    toggle_btn.pack(side=RIGHT)


    btn_frame = Frame(login_win, bg="#f4f4f9")
    btn_frame.pack(pady=20)
    Button(btn_frame, text="Login", width=14, bg="#4da6ff", fg="white",
           font=("Arial", 11, "bold"), command=do_login).grid(row=0, column=0, padx=10)
    Button(btn_frame, text="Sign Up", width=14, bg="#66ff99", fg="black",
           font=("Arial", 11, "bold"), command=do_signup).grid(row=0, column=1, padx=10)


    Label(login_win, text="New user? Click Sign Up to create account.", font=("Arial", 10, "italic"), bg="#f4f4f9").pack(pady=10)

    login_win.mainloop()

# ---------------- Run ----------------
if __name__ == "__main__":
    main()
