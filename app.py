import sqlite3
from tabulate import tabulate

# Connect to SQLite (creates ecommerce.db if not exists)
conn = sqlite3.connect("ecommerce.db")
cursor = conn.cursor()

# Load schema + data from db_init.sql
with open("db_init.sql", "r") as f:
    cursor.executescript(f.read())
conn.commit()

def add_customer():
    name = input("Enter name: ")
    email = input("Enter email: ")
    city = input("Enter city: ")
    cursor.execute("INSERT INTO Customers (name, email, city) VALUES (?,?,?)", (name,email,city))
    conn.commit()
    print("✅ Customer added")

def place_order():
    customer_id = int(input("Enter Customer ID: "))
    product_id = int(input("Enter Product ID: "))
    qty = int(input("Enter Quantity: "))

    cursor.execute("INSERT INTO Orders (customer_id) VALUES (?)", (customer_id,))
    order_id = cursor.lastrowid

    cursor.execute("INSERT INTO Order_Items (order_id, product_id, quantity) VALUES (?,?,?)", 
                   (order_id, product_id, qty))

    cursor.execute("SELECT price FROM Products WHERE product_id=?", (product_id,))
    price = cursor.fetchone()[0]
    total = price * qty

    cursor.execute("INSERT INTO Payments (order_id, amount) VALUES (?,?)", (order_id, total))
    conn.commit()
    print(f"✅ Order placed! Total = ₹{total}")

def show_orders():
    cursor.execute("""
        SELECT o.order_id, c.name, p.name, oi.quantity, py.amount
        FROM Orders o
        JOIN Customers c ON o.customer_id = c.customer_id
        JOIN Order_Items oi ON o.order_id = oi.order_id
        JOIN Products p ON oi.product_id = p.product_id
        JOIN Payments py ON o.order_id = py.order_id
    """)
    rows = cursor.fetchall()
    print(tabulate(rows, headers=["OrderID","Customer","Product","Qty","Amount"]))

def sales_report():
    cursor.execute("""
        SELECT p.name, SUM(oi.quantity) as units_sold, SUM(py.amount) as revenue
        FROM Order_Items oi
        JOIN Products p ON oi.product_id = p.product_id
        JOIN Payments py ON oi.order_id = py.order_id
        GROUP BY p.name
    """)
    rows = cursor.fetchall()
    print(tabulate(rows, headers=["Product","Units Sold","Revenue"]))

while True:
    print("\n=== E-Commerce System ===")
    print("1. Add Customer")
    print("2. Place Order")
    print("3. Show Orders")
    print("4. Sales Report")
    print("5. Exit")
    choice = input("Enter choice: ")

    if choice=="1": add_customer()
    elif choice=="2": place_order()
    elif choice=="3": show_orders()
    elif choice=="4": sales_report()
    elif choice=="5": break
    else: print("❌ Invalid")
