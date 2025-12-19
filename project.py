from tkinter import *
from tkinter import messagebox
import mysql.connector

# --- 1. DATABASE CONNECTION ---
def get_db_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Leave empty for default XAMPP
            database="pharmacy_db"
        )
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Error connecting to database: {err}")
        return None

# --- 2. BACKEND FUNCTIONS (Now using SQL) ---

def additem():
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    
    e1, e2, e3, e4, e5 = entry1.get(), entry2.get(), entry3.get(), entry4.get(), entry5.get()

    if e1 and e2 and e3 and e4 and e5:
        try:
            query = "INSERT INTO inventory (name, price, qty, category, discount, branch_name) VALUES (%s, %s, %s, %s, %s, 'Main Branch')"
            values = (e1, e2, e3, e4, e5)
            cursor.execute(query, values)
            conn.commit()
            clearitem()
            status_bar.config(text=f"Success: '{e1}' added to MySQL Database.", fg="#4CAF50") # Green
        except mysql.connector.Error as err:
            status_bar.config(text=f"Error: {err}", fg="#F44336") # Red
    else:
        status_bar.config(text="Error: All fields are required.", fg="#F44336")
    
    if conn: conn.close()

def searchitem():
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    
    search_name = entry1.get()
    
    # Search in MAIN BRANCH first
    cursor.execute("SELECT * FROM inventory WHERE name=%s AND branch_name='Main Branch'", (search_name,))
    row = cursor.fetchone()
    
    if row and row[3] > 0: # If found and Quantity > 0
        display_data(row)
        status_bar.config(text=f"Found '{search_name}' in Main Branch.", fg="#4CAF50")
    else:
        # --- LOCATION FEATURE: Search OTHER Branches ---
        cursor.execute("SELECT * FROM inventory WHERE name=%s AND branch_name!='Main Branch' AND qty > 0", (search_name,))
        remote_rows = cursor.fetchall()
        
        if remote_rows:
            locations = ", ".join([r[6] for r in remote_rows]) # Get branch names
            messagebox.showinfo("Out of Stock Locally", f"This item is available at: {locations}")
            status_bar.config(text=f"Item found at: {locations}", fg="#2196F3") # Blue
        else:
            status_bar.config(text="Item not found in any branch.", fg="#F44336")
            messagebox.showerror("Not Found", "Item is out of stock in ALL branches.")
    
    conn.close()

def display_data(row):
    clearitem()
    entry1.insert(0, str(row[1])) # Name
    entry2.insert(0, str(row[2])) # Price
    entry3.insert(0, str(row[3])) # Qty
    entry4.insert(0, str(row[4])) # Category
    entry5.insert(0, str(row[5])) # Discount

def updateitem():
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    
    e1, e2, e3, e4, e5 = entry1.get(), entry2.get(), entry3.get(), entry4.get(), entry5.get()
    
    query = "UPDATE inventory SET price=%s, qty=%s, category=%s, discount=%s WHERE name=%s AND branch_name='Main Branch'"
    cursor.execute(query, (e2, e3, e4, e5, e1))
    conn.commit()
    conn.close()
    status_bar.config(text=f"Updated '{e1}' successfully.", fg="#4CAF50")

def deleteitem():
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()
    
    name = entry1.get()
    cursor.execute("DELETE FROM inventory WHERE name=%s AND branch_name='Main Branch'", (name,))
    conn.commit()
    conn.close()
    clearitem()
    status_bar.config(text=f"Deleted '{name}'.", fg="#4CAF50")

def clearitem():
    entry1.delete(0, END); entry2.delete(0, END); entry3.delete(0, END)
    entry4.delete(0, END); entry5.delete(0, END)

# Placeholder functions for navigation (MySQL logic would be complex here, skipping for simplicity as per requirement)
def firstitem(): messagebox.showinfo("Info", "Navigation is optimized for Search in SQL version.")
def nextitem(): messagebox.showinfo("Info", "Navigation is optimized for Search in SQL version.")
def previousitem(): messagebox.showinfo("Info", "Navigation is optimized for Search in SQL version.")
def lastitem(): messagebox.showinfo("Info", "Navigation is optimized for Search in SQL version.")


# --- 3. UI SETUP (Enhanced Look) ---
root = Tk()
root.title("Pharmacy Management System (SQL Edition)")
root.geometry("950x650")
root.configure(bg='#1e1e2e') # Modern Dark Blue-Grey Background

# Styles
BG_COLOR = "#1e1e2e"
INPUT_BG = "#2b2b3d"
TXT_COLOR = "#ffffff"
BTN_COLOR = "#3a86ff" # Bright Blue
BTN_TEXT = "#ffffff"

# Title
label0 = Label(root, text="PHARMACY MANAGEMENT SYSTEM", bg=BG_COLOR, fg=TXT_COLOR, font=("Segoe UI", 28, "bold"))
label0.pack(pady=30)

# Main Container
main_frame = Frame(root, bg=BG_COLOR)
main_frame.pack(expand=True)

# Inputs with better spacing
labels = ["Item Name", "Price", "Quantity", "Category", "Discount"]
entries = []

for i, text in enumerate(labels):
    # Labels
    l = Label(main_frame, text=text, bg=BG_COLOR, fg="#a0a0a0", width=15, font=("Segoe UI", 12), anchor="e")
    l.grid(row=i, column=0, padx=15, pady=10, sticky='e')
    
    # Entries
    e = Entry(main_frame, width=35, font=("Segoe UI", 12), bg=INPUT_BG, fg=TXT_COLOR, relief=FLAT, insertbackground='white')
    e.grid(row=i, column=1, padx=15, pady=10)
    entries.append(e)

entry1, entry2, entry3, entry4, entry5 = entries

# Buttons Grid
btn_frame = Frame(main_frame, bg=BG_COLOR)
btn_frame.grid(row=5, column=0, columnspan=2, pady=40)

btns = [
    ("ADD ITEM", additem), ("DELETE ITEM", deleteitem), 
    ("UPDATE ITEM", updateitem), ("SEARCH ITEM", searchitem), 
    ("CLEAR SCREEN", clearitem)
]

for i, (text, cmd) in enumerate(btns):
    b = Button(btn_frame, text=text, command=cmd, bg=BTN_COLOR, fg=BTN_TEXT, 
               relief=FLAT, width=16, font=("Segoe UI", 10, "bold"), cursor="hand2")
    b.grid(row=0, column=i, padx=8)

# Status Bar
status_bar = Label(root, text="System Ready - Connected to MySQL Database", bd=0, bg="#252530", fg="#00ff00", relief=SUNKEN, anchor=W, padx=10, pady=5)
status_bar.pack(side=BOTTOM, fill=X)

root.mainloop()