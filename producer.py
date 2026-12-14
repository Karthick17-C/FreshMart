
import json
from kafka import KafkaProducer

# Kafka server configuration
KAFKA_SERVER = "localhost:9092"

# Kafka topic name
TOPIC_NAME = "freshmart_orders"

# Create Kafka Producer
producer = KafkaProducer(
    bootstrap_servers=[KAFKA_SERVER],

    value_serializer=lambda data:
        json.dumps(data).encode("utf-8"),

    key_serializer=lambda key:
        key.encode("utf-8")
)


def send_order(order):

    try:
        # Send order to Kafka
        future = producer.send(
            TOPIC_NAME,
            key=order["order_id"],
            value=order
        )

        # Wait for Kafka acknowledgement
        metadata = future.get(timeout=10)

        print("\nOrder successfully sent to Kafka!")

        print("Topic:", metadata.topic)
        print("Partition:", metadata.partition)
        print("Offset:", metadata.offset)

        return {
            "success": True,
            "topic": metadata.topic,
            "partition": metadata.partition,
            "offset": metadata.offset
        }

    except Exception as error:

        print("Kafka Producer Error:", error)

        raise

