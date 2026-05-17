import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt


conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="******",
    database="sakila"
)

customer = pd.read_sql("SELECT * FROM customer", conn)
film = pd.read_sql("SELECT * FROM film", conn)
rental = pd.read_sql("SELECT * FROM rental", conn)
payment = pd.read_sql("SELECT * FROM payment", conn)
inventory = pd.read_sql("SELECT * FROM inventory", conn)
store = pd.read_sql("SELECT * FROM store", conn)
staff = pd.read_sql("SELECT * FROM staff", conn)


dim_customer = customer.copy()
dim_customer["customer_key"] = range(1, len(dim_customer) + 1)
dim_customer["full_name"] = dim_customer["first_name"] + " " + dim_customer["last_name"]

dim_customer = dim_customer[
    ["customer_key", "customer_id", "full_name", "email", "active"]
]


dim_film = film.copy()
dim_film["film_key"] = range(1, len(dim_film) + 1)

dim_film = dim_film[
    ["film_key", "film_id", "title", "description", "release_year",
     "rental_duration", "rental_rate", "replacement_cost", "language_id"]
]


dim_store = store.copy()
dim_store["store_key"] = range(1, len(dim_store) + 1)

dim_store = dim_store[
    ["store_key", "store_id", "manager_staff_id", "address_id"]
]


dim_staff = staff.copy()
dim_staff["staff_key"] = range(1, len(dim_staff) + 1)
dim_staff["full_name"] = dim_staff["first_name"] + " " + dim_staff["last_name"]

dim_staff = dim_staff[
    ["staff_key", "staff_id", "full_name", "email", "active", "store_id"]
]


fact_rental = rental.copy()
fact_rental["rental_key"] = range(1, len(fact_rental) + 1)

fact_rental["rental_date"] = pd.to_datetime(fact_rental["rental_date"])
fact_rental["return_date"] = pd.to_datetime(fact_rental["return_date"])

fact_rental["rental_duration_days"] = (
    fact_rental["return_date"] - fact_rental["rental_date"]
).dt.days

fact_rental["rental_count"] = 1

fact_rental = fact_rental[
    ["rental_key", "rental_id", "rental_date", "return_date",
     "inventory_id", "customer_id", "staff_id",
     "rental_duration_days", "rental_count"]
]


fact_payment = payment.copy()
fact_payment["payment_key"] = range(1, len(fact_payment) + 1)
fact_payment["payment_date"] = pd.to_datetime(fact_payment["payment_date"])
fact_payment["payment_count"] = 1

fact_payment = fact_payment[
    ["payment_key", "payment_id", "customer_id", "staff_id",
     "rental_id", "amount", "payment_date", "payment_count"]
]


fact_inventory = inventory.copy()
fact_inventory["inventory_key"] = range(1, len(fact_inventory) + 1)
fact_inventory["inventory_count"] = 1

fact_inventory = fact_inventory[
    ["inventory_key", "inventory_id", "film_id", "store_id", "inventory_count"]
]

output_path = r"C:\Users\ZBook\Desktop\\"

dim_customer.to_csv(output_path + "Dim_Customer.csv", index=False)
dim_film.to_csv(output_path + "Dim_Film.csv", index=False)
dim_store.to_csv(output_path + "Dim_Store.csv", index=False)
dim_staff.to_csv(output_path + "Dim_Staff.csv", index=False)

fact_rental.to_csv(output_path + "Fact_Rental.csv", index=False)
fact_payment.to_csv(output_path + "Fact_Payment.csv", index=False)
fact_inventory.to_csv(output_path + "Fact_Inventory.csv", index=False)

conn.close()

print("ETL process completed successfully.")
print("CSV files have been created.")
top_films = (
    fact_rental.groupby("inventory_id")["rental_count"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

plt.figure(figsize=(10, 5))
top_films.plot(kind="bar")
plt.title("Top 10 Most Rented Films")
plt.xlabel("Inventory ID")
plt.ylabel("Rental Count")
plt.tight_layout()
plt.savefig(output_path + "top_rented_films.png")
plt.close()



top_customers = (
    fact_payment.groupby("customer_id")["amount"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

plt.figure(figsize=(10, 5))
top_customers.plot(kind="bar")
plt.title("Top 10 Customers by Revenue")
plt.xlabel("Customer ID")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig(output_path + "top_customers_revenue.png")
plt.close()



fact_payment["payment_month"] = fact_payment["payment_date"].dt.to_period("M")

monthly_revenue = (
    fact_payment.groupby("payment_month")["amount"]
    .sum()
)

plt.figure(figsize=(12, 5))
monthly_revenue.plot(kind="line")
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig(output_path + "monthly_revenue_trend.png")
plt.close()

print("Charts created successfully.")