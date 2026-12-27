import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import random
from pathlib import Path

def get_current_path():
    file_path = Path.cwd()
    print(f"current file path is", file_path)
    return file_path

def checking_folder(current_file_path):
    folder_path = current_file_path / "data"

    if folder_path.exists():
        if folder_path.is_dir():
            print("file path is already exist")
        else:
            print("data exist but no folder")
            return None
    else:
        folder_path.mkdir()
        print("folder path is successfully created")

    return folder_path

def file_check(folder_check):
    if folder_check is None:
        return []

    csv_files = sorted(folder_check.glob("*.csv"))
    valid_files = []

    if not csv_files:
        print("There is no CSV file")
        return []

    for file in csv_files:
        if not file.is_file():
            continue
        if file.stat().st_size == 0:
            print(f"{file.name} is empty")
        else:
            if file.is_file():
                print(f"Found CSV: {file.name}")
                valid_files.append(file)
    return valid_files

def read_csv_files(valid_files):
    all_data = []

    for file in valid_files:
        with file.open("r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)

            for row in reader:
                all_data.append(row)

    return all_data

def validate_order(all_data):
    validate_data = []
    for order in all_data:
        try:
            customer = order.get("Customer")
            product = order.get("Product")
            quantity = int(order.get("Quantity"))
            unit_price = Decimal(order.get("Unit Price"))
            if (
                not customer or not customer.strip()
                or not product or not product.strip()
                or quantity <= 0
                or not unit_price.is_finite() or unit_price < 0
            ):
                continue
        except (TypeError, ValueError, InvalidOperation):
            continue
        validate_data.append(order)
    return validate_data

def group_orders(validate_data):
    customers = {}

    for cus in validate_data:
        customer = cus["Customer"]

        if customer in customers:
            print("already have")
        else:
            print("new customer")
            customers[customer] = []

        customers[customer].append(cus)

    return customers

def generate_inv_number(prefix="INV"):
    date_part = datetime.now().strftime("%Y%m%d")
    random_part = random.randint(10000,99999)
    inv_number = f"{prefix}-{date_part}-{random_part}"
    return inv_number

def calculate_subtotal(customer_order):
    
    for customer, orders in customer_order.items():
        print(f"\nCustomer: {customer}")
        sub_total = 0

        for order in orders:
            print(f"  Quantity: {order['Quantity']}")
            print(f"  Unit Price: {order['Unit Price']}")
            print(f"  sub total for {order['Product']} is {order['Total']}")

            if customer == order["Customer"]:
                sub_total += Decimal(order['Total'])

        if "SubTotal" not in order:
            order["SubTotal"] = sub_total

        print("  sub_total:", sub_total)
    return customer_order

def calculate_dis(total_price):
    if total_price > 500:
        dis = 10/100
    else:
        dis = 5/100

    return Decimal(dis)

def calculate_total(sub_total):

    for customer, orders in sub_total.items():

        print(f"\nCustomer: {customer}")

        final_amount = Decimal("0")

        for order in orders:

            if "SubTotal" in order:
                dis = calculate_dis(order["SubTotal"])
                print(round(dis,2))
                final_amount = order["SubTotal"] - round(dis,2)

        print("Final Amount:", round(final_amount,2))

    return final_amount

def main():
    total_price = 0
    current_file_path = get_current_path()

    folder_check = checking_folder(current_file_path)

    files = file_check(folder_check)

    all_data = read_csv_files(files)
    print(all_data)

    validate_data = validate_order(all_data)

    customer_by_order = group_orders(validate_data)
    sub_total = calculate_subtotal(customer_by_order)
    total = calculate_total(sub_total)

if __name__ == "__main__":
    main()
