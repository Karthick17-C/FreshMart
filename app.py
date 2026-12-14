from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import FileResponse

from producer import send_order

app = FastAPI(title="FreshMart Ordering System")

BASE_DIR = Path(__file__).resolve().parent


@app.get("/")
def home():

    return FileResponse(
        BASE_DIR / "templates" / "index.html"
    )


@app.post("/place-order")
def place_order(

    customer_name: str = Form(...),

    product_type: str = Form(...),

    product_name: str = Form(...),

    quantity: float = Form(...),

    delivery_phone: str = Form(...),

    delivery_address: str = Form(...),

    city: str = Form(...),

    pincode: str = Form(...),

):

    if quantity <= 0:

        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero"
        )

    order = {

        "order_id": "FM-" + uuid4().hex[:8].upper(),

        "customer_name": customer_name.strip(),

        "product_type": product_type,

        "product_name": product_name.strip(),

        "quantity": quantity,

        "delivery": {

            "phone": delivery_phone.strip(),

            "address": delivery_address.strip(),

            "city": city.strip(),

            "pincode": pincode.strip(),
        },

        "order_status": "PLACED",

        "order_time": datetime.now()
            .astimezone()
            .isoformat(timespec="seconds"),
    }

    try:

        kafka_result = send_order(order)

    except Exception as error:

        print("Unable to publish order:", error)

        raise HTTPException(

            status_code=503,

            detail=(
                "Unable to send order to Kafka. "
                "Check that the Kafka broker is running."
            ),

        ) from error

    return {

        "message": (
            "Order placed in Kafka. Airflow will process it "
            "and update Excel Online on its next scheduled run."
        ),

        "order": order,

        "kafka": kafka_result,
    }


@app.get("/health")
def health():

    return {
        "status": "FreshMart API is running"
    }

