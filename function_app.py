import json
import logging
from datetime import datetime, timezone

import azure.functions as func
from azure.eventhub import EventHubProducerClient, EventData
from azure.identity import DefaultAzureCredential

from telemetry_generator import BUILDINGS, generate_reading


app = func.FunctionApp()

credential = DefaultAzureCredential()

producer = EventHubProducerClient(
    fully_qualified_namespace="ecoguardian-eh-dev.servicebus.windows.net",
    eventhub_name="energy-readings",
    credential=credential
)


@app.timer_trigger(
    schedule="0 */15 * * * *",
    arg_name="timer",
    run_on_startup=False,
    use_monitor=True
)

def generate_energy_telemetry(timer: func.TimerRequest) -> None:

    logging.info("EcoGuardian telemetry simulator started.")

    timestamp = datetime.now(timezone.utc)

    batch = producer.create_batch()

    for building in BUILDINGS:
        reading = generate_reading(building, timestamp)

        batch.add(
            EventData(json.dumps(reading))
        )

    producer.send_batch(batch)

    logging.info("Sent 10 building telemetry events to Event Hubs.")