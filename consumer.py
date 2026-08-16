import json

from azure.eventhub import EventHubConsumerClient
from azure.identity import AzureCliCredential


FULLY_QUALIFIED_NAMESPACE = "ecoguardian-eh-dev.servicebus.windows.net"
EVENTHUB_NAME = "energy-readings"
CONSUMER_GROUP = "$Default"


credential = AzureCliCredential()


def on_event(partition_context, event):
    body = event.body_as_str()

    reading = json.loads(body)

    print(
        f"{reading['building_id']} | "
        f"{reading['timestamp']} | "
        f"{reading['energy_kwh']} kWh | "
        f"Occupancy: {reading['occupancy']}"
    )

    partition_context.update_checkpoint(event)


consumer = EventHubConsumerClient(
    fully_qualified_namespace=FULLY_QUALIFIED_NAMESPACE,
    eventhub_name=EVENTHUB_NAME,
    consumer_group=CONSUMER_GROUP,
    credential=credential
)


print("EcoGuardian consumer listening...")

with consumer:
    consumer.receive(
        on_event=on_event,
        starting_position="-1"
    )