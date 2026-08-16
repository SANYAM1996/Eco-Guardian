from azure.eventhub import EventHubProducerClient, EventData
from azure.identity import AzureCliCredential
import random
import time
import json
from datetime import datetime, timedelta
credential = AzureCliCredential()

producer = EventHubProducerClient(
    fully_qualified_namespace="ecoguardian-eh-dev.servicebus.windows.net",
    eventhub_name="energy-readings",
    credential=credential
)


BUILDINGS = [
    {"id": "BLD-001", "name": "Dublin HQ", "type": "office", "base_kwh": 12},
    {"id": "BLD-002", "name": "Cork Office", "type": "office", "base_kwh": 9},
    {"id": "BLD-003", "name": "Galway Office", "type": "office", "base_kwh": 8},
    {"id": "BLD-004", "name": "Limerick Office", "type": "office", "base_kwh": 7},
    {"id": "BLD-005", "name": "Waterford Office", "type": "office", "base_kwh": 6},
    {"id": "BLD-006", "name": "Data Centre A", "type": "data_center", "base_kwh": 45},
    {"id": "BLD-007", "name": "Warehouse A", "type": "warehouse", "base_kwh": 18},
    {"id": "BLD-008", "name": "Retail Site A", "type": "retail", "base_kwh": 10},
    {"id": "BLD-009", "name": "School A", "type": "school", "base_kwh": 8},
    {"id": "BLD-010", "name": "Hospital Support", "type": "healthcare", "base_kwh": 22},
]


def get_occupancy(building_type, hour):
    if building_type == "office":
        return random.randint(50, 200) if 8 <= hour < 18 else 0

    if building_type == "school":
        return random.randint(100, 400) if 8 <= hour < 16 else 0

    if building_type == "retail":
        return random.randint(20, 120) if 9 <= hour < 21 else 0

    if building_type == "warehouse":
        return random.randint(10, 50) if 6 <= hour < 22 else 2

    if building_type == "data_center":
        return random.randint(5, 20)

    if building_type == "healthcare":
        return random.randint(20, 80)

    return 0


def calculate_energy(building, occupancy, temperature):
    base = building["base_kwh"]

    occupancy_load = occupancy * 0.03

    temperature_load = 0

    if temperature < 8:
        temperature_load = (8 - temperature) * 0.6
    elif temperature > 22:
        temperature_load = (temperature - 22) * 0.5

    random_noise = random.uniform(-1.5, 1.5)

    energy = base + occupancy_load + temperature_load + random_noise

    return max(round(energy, 2), 0)


def generate_reading(building, timestamp):
    hour = timestamp.hour

    if 0 <= hour < 6:
        temperature = random.uniform(8, 12)
    elif 6 <= hour < 12:
        temperature = random.uniform(11, 16)
    elif 12 <= hour < 18:
        temperature = random.uniform(15, 20)
    else:
        temperature = random.uniform(11, 16)

    occupancy = get_occupancy(building["type"], hour)

    energy_kwh = calculate_energy(
        building,
        occupancy,
        temperature
    )

    return {
        "building_id": building["id"],
        "building_name": building["name"],
        "building_type": building["type"],
        "timestamp": timestamp.isoformat(),
        "energy_kwh": energy_kwh,
        "occupancy": occupancy,
        "outside_temperature_c": round(temperature, 1)
    }


if __name__ == "__main__":
    simulated_time = datetime(2026, 8, 15, 0, 0)

    while True:

        print(f"\n--- SIMULATED TIME: {simulated_time} ---")

        for building in BUILDINGS:

            reading = generate_reading(
                building,
                simulated_time
            )

            event_data_batch = producer.create_batch()

            event_data_batch.add(
                EventData(json.dumps(reading))
            )

            producer.send_batch(event_data_batch)

            print("Sent:", json.dumps(reading))

        simulated_time += timedelta(minutes=15)

        time.sleep(2)