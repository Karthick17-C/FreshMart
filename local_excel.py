
import os
from pathlib import Path
from openpyxl import Workbook, load_workbook

# Excel file location
EXCEL_FILE = Path(
    os.getenv(
        "FRESHMART_EXCEL_PATH",
        str(Path.home() / "freshmart_project" / "orders.xlsx")
    )
)

# Excel column headings
HEADERS = [
    "Order ID",
    "Customer Name",
    "Product Type",
    "Product Name",
    "Quantity (kg)",
    "Delivery Phone",
    "Delivery Address",
    "City",
    "Pincode",
    "Order Status",
    "Order Time"
]


def append_order_to_local_excel(order):
    """
    Save a FreshMart order into the local Excel workbook.
    Creates orders.xlsx automatically if it does not exist.
    """

    EXCEL_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Open existing workbook or create a new one
    if EXCEL_FILE.exists():
        workbook = load_workbook(EXCEL_FILE)

        if "Orders" in workbook.sheetnames:
            worksheet = workbook["Orders"]
        else:
            worksheet = workbook.create_sheet("Orders")

    else:
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "Orders"

    # Add headings if the worksheet is empty
    if worksheet.max_row == 1 and worksheet["A1"].value is None:
        worksheet.append(HEADERS)

    # Avoid duplicate orders
    existing_ids = {
        worksheet.cell(row, 1).value
        for row in range(2, worksheet.max_row + 1)
    }

    order_id = order.get("order_id", "")

    if order_id and order_id in existing_ids:
        workbook.close()
        return f"Order {order_id} already exists"

    # Support both nested and flat delivery information
    delivery = order.get("delivery") or {}

    row = [
        order_id,
        order.get("customer_name", ""),
        order.get("product_type", ""),
        order.get("product_name", ""),
        order.get("quantity", ""),
        delivery.get("phone", order.get("delivery_phone", "")),
        delivery.get("address", order.get("delivery_address", "")),
        delivery.get("city", order.get("city", "")),
        delivery.get("pincode", order.get("pincode", "")),
        order.get("order_status", "PLACED"),
        order.get("order_time", "")
    ]

    # Append order details
    worksheet.append(row)

    # Format worksheet
    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions

    # Save workbook
    workbook.save(EXCEL_FILE)
    workbook.close()

    print(f"Order {order_id} saved successfully to {EXCEL_FILE}")

    return f"Order {order_id} saved to {EXCEL_FILE}"


if __name__ == "__main__":
    # Test with a sample order
    sample_order = {
        "order_id": "FM-TEST001",
        "customer_name": "Test Customer",
        "product_type": "Fruit",
        "product_name": "Apple",
        "quantity": 2,
        "delivery": {
            "phone": "9876543210",
            "address": "Test Street",
            "city": "Erode",
            "pincode": "638001"
        },
        "order_status": "PLACED",
        "order_time": "2026-12-14 10:00:00"
    }

    print(append_order_to_local_excel(sample_order))
