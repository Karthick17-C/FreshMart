
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import os
import sys

from airflow.sdk import dag, task


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


KAFKA_SERVER = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

TOPIC_NAME = os.getenv(
    "KAFKA_TOPIC",
    "freshmart_orders"
)

CONSUMER_GROUP = os.getenv(
    "KAFKA_CONSUMER_GROUP",
    "freshmart-consumer-group"
)

MAX_MESSAGES_PER_RUN = int(
    os.getenv("FRESHMART_MAX_MESSAGES_PER_RUN", "50")
)

POLL_TIMEOUT_MS = int(
    os.getenv("FRESHMART_KAFKA_POLL_TIMEOUT_MS", "10000")
)


# --------------------------------------------------
# AIRFLOW DAG
# --------------------------------------------------

@dag(
    dag_id="freshmart_kafka_to_excel",

    description="Process FreshMart Kafka orders and save them to local Excel",

    schedule="*/1 * * * *",

    start_date=datetime(
        2026, 1, 1, tzinfo=timezone.utc
    ),

    catchup=False,

    max_active_runs=1,

    default_args={
        "owner": "freshmart",
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
    },

    tags=["freshmart", "kafka", "local-excel", "etl"])


def freshmart_kafka_to_excel():

    @task
    def consume_and_write_orders():

        from kafka import KafkaConsumer
        from kafka.structs import OffsetAndMetadata

        # Import local Excel helper
        from local_excel import append_order_to_local_excel

        consumer = KafkaConsumer(

            TOPIC_NAME,

            bootstrap_servers=[KAFKA_SERVER],

            group_id=CONSUMER_GROUP,

            enable_auto_commit=False,

            auto_offset_reset="earliest",

            value_deserializer=lambda raw:
                json.loads(raw.decode("utf-8")),

            request_timeout_ms=30000,

            session_timeout_ms=10000,
        )

        processed = 0

        try:

            records_by_partition = consumer.poll(

                timeout_ms=POLL_TIMEOUT_MS,

                max_records=MAX_MESSAGES_PER_RUN,
            )

            if not records_by_partition:

                print("No FreshMart orders waiting in Kafka.")

                return {
                    "processed": 0,
                    "topic": TOPIC_NAME
                }

            for topic_partition, records in records_by_partition.items():

                for record in records:

                    order = record.value

                    order_id = order.get(
                        "order_id", "UNKNOWN"
                    )

                    print(
                        f"Processing order {order_id}; "
                        f"topic={record.topic}, "
                        f"partition={record.partition}, "
                        f"offset={record.offset}"
                    )

                    # Save order to local Excel workbook
                    result = append_order_to_local_excel(order)

                    print(result)

                    # Commit Kafka offset only after Excel save succeeds
                    consumer.commit(
                        offsets={
                            topic_partition:
                            OffsetAndMetadata(
                                record.offset + 1, "", -1
                            )
                        }
                    )

                    processed += 1

                    print(
                        f"Excel updated and Kafka offset committed: "
                        f"{order_id}"
                    )

            return {
                "processed": processed,
                "topic": TOPIC_NAME
            }

        finally:

            consumer.close()

    consume_and_write_orders()


# Register DAG
freshmart_kafka_to_excel()
