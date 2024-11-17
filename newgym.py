import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class GymManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Gym Management System")
        self.root.geometry("1200x700")

        # Variables
        self.var_member_id = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_email = tk.StringVar()
        self.var_gender = tk.StringVar(value="Select Gender")
        self.var_contact = tk.StringVar()
        self.var_dob = tk.StringVar()
        self.var_membership_type = tk.StringVar(value="Select Membership Type")
        self.var_address = tk.StringVar()
        self.var_search_by = tk.StringVar(value="Select")
        self.var_search_text = tk.StringVar()

        # Initialize Database
        self.create_database()

        # Title
        title = tk.Label(self.root, text="Gym Management System", 
                         font=("Calibri", 30, "bold"), bg="#2C3E50", fg="white")
        title.pack(side=tk.TOP, fill=tk.X)

        # Form Frame
        form_frame = tk.LabelFrame(self.root, text="Member Details", font=("Calibri", 12, "bold"))
        form_frame.place(x=10, y=55, width=580, height=615)

        # Input Fields
        fields = [
            ("Member ID:", self.var_member_id),
            ("Name:", self.var_name),
            ("Email:", self.var_email),
            ("Gender:", self.var_gender, ["Male", "Female", "Other"]),
            ("Contact:", self.var_contact),
            ("DOB:", self.var_dob),
            ("Membership Type:", self.var_membership_type, ["Basic", "Premium", "VIP"]),
            ("Address:", self.var_address)
        ]
        
        for i, (label, var, *values) in enumerate(fields):
            tk.Label(form_frame, text=label, font=("Calibri", 12)).grid(row=i, column=0, padx=5, pady=5, sticky=tk.W)
            if values:
                combo = ttk.Combobox(form_frame, textvariable=var, font=("Calibri", 12), state="readonly", values=values[0])
                combo.grid(row=i, column=1, padx=5, pady=5, sticky=tk.W)
                combo.current(0)
            else:
                entry = ttk.Entry(form_frame, textvariable=var, font=("Calibri", 12))
                entry.grid(row=i, column=1, padx=5, pady=5, sticky=tk.W)

        # Buttons Frame
        btn_frame = tk.Frame(form_frame, bd=2, relief=tk.RIDGE)
        btn_frame.place(x=10, y=400, width=555, height=150)

        # Buttons
        tk.Button(btn_frame, text="Add", command=self.add_member, font=("Calibri", 12, "bold"), width=15, bg="#2ecc71", fg="white").grid(row=0, column=0, padx=5, pady=10)
        tk.Button(btn_frame, text="Update", command=self.update_member, font=("Calibri", 12, "bold"), width=15, bg="#3498db", fg="white").grid(row=0, column=1, padx=5, pady=10)
        tk.Button(btn_frame, text="Delete", command=self.delete_member, font=("Calibri", 12, "bold"), width=15, bg="#e74c3c", fg="white").grid(row=1, column=0, padx=5, pady=10)
        tk.Button(btn_frame, text="Clear", command=self.clear_fields, font=("Calibri", 12, "bold"), width=15, bg="#f39c12", fg="white").grid(row=1, column=1, padx=5, pady=10)

        # Search Frame
        search_frame = tk.LabelFrame(self.root, text="Search Member", font=("Calibri", 12, "bold"))
        search_frame.place(x=600, y=55, width=570, height=70)

        search_options = ["member_id", "name", "contact"]
        search_combo = ttk.Combobox(search_frame, textvariable=self.var_search_by, font=("Calibri", 12), state="readonly", values=search_options)
        search_combo.grid(row=0, column=0, padx=5, pady=10)
        search_combo.current(0)

        search_entry = ttk.Entry(search_frame, textvariable=self.var_search_text, font=("Calibri", 12))
        search_entry.grid(row=0, column=1, padx=5, pady=10)
        
        tk.Button(search_frame, text="Search", command=self.search_member, font=("Calibri", 12, "bold"), width=15, bg="#2ecc71", fg="white").grid(row=0, column=2, padx=5, pady=10)

        # Member Table
        table_frame = tk.Frame(self.root, bd=4, relief=tk.RIDGE)
        table_frame.place(x=600, y=135, width=570, height=535)

        scroll_x = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        scroll_y = tk.Scrollbar(table_frame, orient=tk.VERTICAL)
        self.member_table = ttk.Treeview(table_frame, columns=("member_id", "name", "email", "gender", "contact", "dob", "membership_type", "address"), xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)
        
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.config(command=self.member_table.xview)
        scroll_y.config(command=self.member_table.yview)
        
        self.member_table.heading("member_id", text="Member ID")
        self.member_table.heading("name", text="Name")
        self.member_table.heading("email", text="Email")
        self.member_table.heading("gender", text="Gender")
        self.member_table.heading("contact", text="Contact")
        self.member_table.heading("dob", text="DOB")
        self.member_table.heading("membership_type", text="Membership Type")
        self.member_table.heading("address", text="Address")
        
        self.member_table['show'] = 'headings'
        
        for col in ("member_id", "name", "email", "gender", "contact", "dob", "membership_type", "address"):
            self.member_table.column(col, width=100)
        
        self.member_table.pack(fill=tk.BOTH, expand=1)
        self.member_table.bind("<ButtonRelease-1>", self.get_cursor)

        self.fetch_data()

    def create_database(self):
        conn = sqlite3.connect('gym_management.db')
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS members (
                member_id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                gender TEXT,
                contact TEXT,
                dob TEXT,
                membership_type TEXT,
                address TEXT
            )
        """)
        conn.commit()
        conn.close()

    def add_member(self):
        if self.var_member_id.get() == "" or self.var_name.get() == "":
            messagebox.showerror("Error", "All fields are required!")
        else:
            try:
                conn = sqlite3.connect('gym_management.db')
                cursor = conn.cursor()
                cursor.execute("INSERT INTO members VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (
                    self.var_member_id.get(),
                    self.var_name.get(),
                    self.var_email.get(),
                    self.var_gender.get(),
                    self.var_contact.get(),
                    self.var_dob.get(),
                    self.var_membership_type.get(),
                    self.var_address.get()
                ))
                conn.commit()
                self.fetch_data()
                conn.close()
                messagebox.showinfo("Success", "Member added successfully!")
                self.clear_fields()
            except Exception as e:
                messagebox.showerror("Error", f"Error occurred: {str(e)}")

    def fetch_data(self):
        conn = sqlite3.connect('gym_management.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM members")
        rows = cursor.fetchall()
        if rows:
            self.member_table.delete(*self.member_table.get_children())
            for row in rows:
                self.member_table.insert('', tk.END, values=row)
        conn.close()

    def get_cursor(self, event):
        cursor_row = self.member_table.focus()
        contents = self.member_table.item(cursor_row)
        row = contents['values']
        self.var_member_id.set(row[0])
        self.var_name.set(row[1])
        self.var_email.set(row[2])
        self.var_gender.set(row[3])
        self.var_contact.set(row[4])
        self.var_dob.set(row[5])
        self.var_membership_type.set(row[6])
        self.var_address.set(row[7])

    def update_member(self):
        if self.var_member_id.get() == "":
            messagebox.showerror("Error", "Please select a member to update!")
        else:
            try:
                conn = sqlite3.connect('gym_management.db')
                cursor = conn.cursor()
                cursor.execute("""UPDATE members SET 
                                name=?, email=?, gender=?, contact=?,
                                dob=?, membership_type=?, address=? WHERE member_id=?""",
                             (self.var_name.get(),
                              self.var_email.get(),
                              self.var_gender.get(),
                              self.var_contact.get(),
                              self.var_dob.get(),
                              self.var_membership_type.get(),
                              self.var_address.get(),
                              self.var_member_id.get()))
                conn.commit()
                self.fetch_data()
                conn.close()
                messagebox.showinfo("Success", "Member information has been updated!")
                self.clear_fields()
            except Exception as e:
                messagebox.showerror("Error", f"Error occurred: {str(e)}")

    def delete_member(self):
        if self.var_member_id.get() == "":
            messagebox.showerror("Error", "Select a member to delete!")
        else:
            try:
                delete = messagebox.askyesno("Delete Member", "Do you want to delete this member?")
                if delete:
                    conn = sqlite3.connect('gym_management.db')
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM members WHERE member_id=?", (self.var_member_id.get(),))
                    conn.commit()
                    self.fetch_data()
                    conn.close()
                    messagebox.showinfo("Success", "Member has been deleted!")
                    self.clear_fields()
            except Exception as e:
                messagebox.showerror("Error", f"Error occurred: {str(e)}")

    def clear_fields(self):
        self.var_member_id.set("")
        self.var_name.set("")
        self.var_email.set("")
        self.var_gender.set("Select Gender")
        self.var_contact.set("")
        self.var_dob.set("")
        self.var_membership_type.set("Select Membership Type")
        self.var_address.set("")

    def search_member(self):
        if self.var_search_by.get() == "Select":
            messagebox.showerror("Error", "Select search criteria!")
        elif self.var_search_text.get() == "":
            messagebox.showerror("Error", "Enter search text!")
        else:
            try:
                conn = sqlite3.connect('gym_management.db')
                cursor = conn.cursor()
                cursor.execute(f"SELECT * FROM members WHERE {self.var_search_by.get()} LIKE ?", ('%' + self.var_search_text.get() + '%',))
                rows = cursor.fetchall()
                if rows:
                    self.member_table.delete(*self.member_table.get_children())
                    for row in rows:
                        self.member_table.insert('', tk.END, values=row)
                else:
                    messagebox.showinfo("Not Found", "No matching records found!")
                conn.close()
            except Exception as e:
                messagebox.showerror("Error", f"Error occurred: {str(e)}")

# Main execution
if __name__ == "__main__":
    root = tk.Tk()
    app = GymManagementSystem(root)
    root.mainloop()
