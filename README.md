
# FreshMart – Order Processing System

A real-time order processing project using FastAPI, Apache Kafka, Apache Airflow, and Excel.

## Technologies Used
- Python
- FastAPI
- Apache Kafka
- Apache Airflow
- OpenPyXL
- Docker
- LibreOffice

## How to Run the Project

### 1. Start Kafka

```bash
sudo docker start freshmart-kafka
```

### 2. Start Airflow

Open Terminal 1:

```bash
cd ~/freshmart_project
source ~/freshmart-airflow-venv/bin/activate

export AIRFLOW_HOME="$HOME/airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$HOME/freshmart_project/airflow/dags"

airflow standalone
```

Open Airflow UI: http://localhost:8080

Enable the `freshmart_kafka_to_excel` DAG.

### 3. Start FastAPI

Open Terminal 2:

```bash
cd ~/freshmart_project
source venv/bin/activate

python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Open FreshMart: http://localhost:8000

### 4. View Orders in Excel

After placing an order and allowing Airflow to process it, run:

```bash
libreoffice --calc ~/freshmart_project/orders.xlsx
```

## Project Workflow

Customer → FastAPI → Kafka → Airflow → Excel

## Note

The project currently saves orders to a local Excel workbook (`orders.xlsx`). Automatic Excel Online synchronization is not implemented.
