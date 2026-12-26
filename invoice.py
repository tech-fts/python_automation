import csv
import datetime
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
    csv_files = list(folder_check.glob("*.csv"))
    valid_files = []

    if not csv_files:
        print("There is no CSV file")
        return

    for file in csv_files:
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
        # print(f"order quantity {order["Quantity"]} order price {order["Unit Price"]} ")

        # total = int(order["Quantity"]) * float(order["Unit Price"])

        # print(f"each total {total}")
        # print(f"customer name : {order["Customer"]}")
        if order["Quantity"] is not None and order["Unit Price"] is not None:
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
    inv_number = {prefix}-{date_part}-{random_part}
    return inv_number

def calculate_subtotal(customer_order):
    for customer, orders in customer_order.items():
        print(f"\nCustomer: {customer}")

        for order in orders:
            print(f"  Quantity: {order['Quantity']}")
            print(f"  Unit Price: {order['Unit Price']}")

            sub_total = float(order['Unit Price']) * int(order['Quantity'])

            print(f"  sub total for {order['Product']} is {sub_total}")


def main():
    current_file_path = get_current_path()

    folder_check = checking_folder(current_file_path)

    files = file_check(folder_check)

    all_data = read_csv_files(files)
    print(all_data)

    validate_data = validate_order(all_data)

    customer_by_order = group_orders(validate_data)
    calculate_subtotal(customer_by_order)

main()