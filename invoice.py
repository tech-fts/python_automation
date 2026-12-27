import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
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
        sub_total = Decimal("0.00")

        for order in orders:
            line_total = (Decimal(order["Unit Price"]) * int(order["Quantity"])).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            print(f"  Quantity: {order['Quantity']}")
            print(f"  Unit Price: {order['Unit Price']}")
            print(f"  sub total for {order['Product']} is {line_total}")
            order["Total"] = line_total
            order.pop("SubTotal", None)
            sub_total += line_total

        if orders:
            orders[-1]["SubTotal"] = sub_total
        print("  sub_total:", sub_total)
    return customer_order


def calculate_dis(total_price):
    return Decimal("0.10") if total_price > 500 else Decimal("0.05")


def calculate_total(sub_total):
    final_amount = Decimal("0.00")
    for customer, orders in sub_total.items():
        print(f"\nCustomer: {customer}")
        final_amount = Decimal("0.00")
        for order in orders:
            if "SubTotal" in order:
                discount = (order["SubTotal"] * calculate_dis(order["SubTotal"])).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
                final_amount = order["SubTotal"] - discount
                order["Discount"] = discount
                order["final_amount"] = final_amount
        print("Final Amount:", final_amount)
    return final_amount


def create_invoice(customer, orders, invoice_number=None, invoice_date=None, discount_rate=None):
    """Return a text invoice for one customer's validated orders."""
    if not orders:
        raise ValueError("Cannot create an invoice without orders")

    invoice_number = invoice_number or generate_inv_number()
    invoice_date = invoice_date or orders[0].get("Date") or datetime.now().strftime("%Y-%m-%d")
    subtotal = Decimal("0.00")
    item_lines = []
    for order in orders:
        quantity = int(order["Quantity"])
        unit_price = Decimal(order["Unit Price"])
        line_total = (unit_price * quantity).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        subtotal += line_total
        details = f"{quantity} x {unit_price:.2f}"
        item_lines.append(f"{order['Product']:<12} {details:>9} {line_total:>9.2f}")

    rate = calculate_dis(subtotal) if discount_rate is None else Decimal(str(discount_rate))
    if not rate.is_finite() or not Decimal("0") <= rate <= Decimal("1"):
        raise ValueError("Discount rate must be between 0 and 1")
    discount = (subtotal * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total = subtotal - discount
    width = max(32, *(len(line) for line in item_lines))
    separator = "-" * width
    border = "=" * width
    lines = [
        border,
        "INVOICE".center(width).rstrip(),
        border,
        f"Invoice No: {invoice_number}",
        f"Date: {invoice_date}",
        f"Customer: {customer}",
        separator,
        *item_lines,
        separator,
        f"{'Subtotal':<{width - 10}}{subtotal:>10.2f}",
        f"{'Discount':<{width - 10}}{discount:>10.2f}",
        f"{'Total':<{width - 10}}{total:>10.2f}",
        border,
    ]
    return "\n".join(lines) + "\n"


def save_invoice(invoice_content, invoice_number, output_dir="invoices"):
    """Save a UTF-8 invoice without overwriting an existing file; return its path."""
    if not invoice_number or any(
        not (character.isalnum() or character in "-_") for character in invoice_number
    ):
        raise ValueError("Invoice number must contain only letters, numbers, hyphens, or underscores")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    invoice_path = output_dir / f"{invoice_number}.txt"
    with invoice_path.open("x", encoding="utf-8", newline="\n") as invoice_file:
        invoice_file.write(invoice_content)
    return invoice_path


def main():
    current_file_path = get_current_path()

    folder_check = checking_folder(current_file_path)

    files = file_check(folder_check)

    all_data = read_csv_files(files)
    print(all_data)

    validate_data = validate_order(all_data)

    customer_by_order = group_orders(validate_data)
    sub_total = calculate_subtotal(customer_by_order)
    total = calculate_total(sub_total)

    for customer, orders in customer_by_order.items():
        invoice_number = generate_inv_number()
        invoice_content = create_invoice(customer, orders, invoice_number)
        invoice_path = save_invoice(invoice_content, invoice_number, current_file_path / "invoices")
        print(invoice_content, end="")
        print(f"Saved invoice: {invoice_path}")

if __name__ == "__main__":
    main()
