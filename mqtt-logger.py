import csv
import json
import os
import argparse
import re
from datetime import datetime

import paho.mqtt.client as mqtt

# ==========================================================
# MQTT CONFIGURATION
# ==========================================================

BROKER_IP = "192.168.5.102"
BROKER_PORT = 1883

USERNAME = "a1fence"
PASSWORD = "A1Fence@123"

TOPIC = "Master/Data/2/Data"

# ==========================================================
# LOG FILE
# ==========================================================

os.makedirs("logs", exist_ok=True)

parser = argparse.ArgumentParser(
    description="Log MQTT sensor data to a CSV file."
)
parser.add_argument(
    "number",
    nargs="?",
    default="",
    help="Optional number to append to filename."
)

parser.add_argument(
    "word",
    nargs="?",
    default="",
    help="Optional word to append to filename."
)

args = parser.parse_args()

number_part = str(args.number).strip()
word_part = str(args.word).strip()

# sanitize
number_part = re.sub(r'[<>:"/\\|?*]', "_", number_part)
word_part = re.sub(r'[<>:"/\\|?*]', "_", word_part)

extra_parts = []

if number_part:
    extra_parts.append(number_part)

if word_part:
    extra_parts.append(word_part)

extra_file_name = f" {' '.join(extra_parts)}" if extra_parts else ""

CSV_FILE = os.path.join(
    "logs",
    f"mqtt_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}{extra_file_name}.csv"
)

print("CSV FILE:")
print(os.path.abspath(CSV_FILE))

# ==========================================================
# CSV HEADER
# ==========================================================

CSV_HEADERS = [
    "timestamp",
    "cycle",
    "sensor_id",

    "Frame_count",
    "Voltage",
    "Temperature",

    "status",
    "s",
    "alarm_status",

    "orient_x",
    "orient_y",
    "orient_z",

    "tilt_ready",
    "tilt_angle",
    "tilt_alarm",

    "baseline_x",
    "baseline_y",
    "baseline_z",

    "filtered_x",
    "filtered_y",
    "filtered_z",

    "roll",
    "pitch",

    "kp1_x",
    "kp1_y",
    "kp1_z",

    "kp2_x",
    "kp2_y",
    "kp2_z",

    "kp3_x",
    "kp3_y",
    "kp3_z",
]

with open(
    CSV_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=CSV_HEADERS
    )

    writer.writeheader()

print("CSV header created")

# ==========================================================
# MQTT CALLBACKS
# ==========================================================


def on_connect(client, userdata, flags, rc):

    if rc == 0:

        print("Connected")

        client.subscribe(TOPIC)

        print(f"Subscribed to: {TOPIC}")

    else:

        print(f"Connection failed: {rc}")


def on_message(client, userdata, msg):

    try:

        payload = json.loads(
            msg.payload.decode(
                "utf-8",
                errors="replace"
            )
        )

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        cycle = payload.get("cycle")

        sensors = payload.get(
            "sensor_data",
            {}
        )

        with open(
            CSV_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as f:

            writer = csv.DictWriter(
                f,
                fieldnames=CSV_HEADERS
            )

            for sensor_id, sensor in sensors.items():

                orient = sensor.get(
                    "Orientation_parameter",
                    []
                )

                tilt = sensor.get(
                    "Tilt",
                    {}
                )

                debug = tilt.get(
                    "debug",
                    {}
                )

                baseline = debug.get(
                    "baseline",
                    []
                )

                filtered = debug.get(
                    "filtered",
                    []
                )

                kp1 = sensor.get(
                    "kp1",
                    []
                )

                kp2 = sensor.get(
                    "kp2",
                    []
                )

                kp3 = sensor.get(
                    "kp3",
                    []
                )

                row = {
                    "timestamp": timestamp,
                    "cycle": cycle,
                    "sensor_id": sensor_id,

                    "Frame_count":
                        sensor.get("Frame_count"),

                    "Voltage":
                        sensor.get("Voltage"),

                    "Temperature":
                        sensor.get("Temperature"),

                    "status":
                        sensor.get("status"),

                    "s":
                        sensor.get("s"),

                    "alarm_status":
                        sensor.get("alarm_status"),

                    "orient_x":
                        orient[0] if len(orient) > 0 else None,

                    "orient_y":
                        orient[1] if len(orient) > 1 else None,

                    "orient_z":
                        orient[2] if len(orient) > 2 else None,

                    "tilt_ready":
                        tilt.get("ready"),

                    "tilt_angle":
                        tilt.get("angle"),

                    "tilt_alarm":
                        tilt.get("alarm"),

                    "baseline_x":
                        baseline[0] if len(baseline) > 0 else None,

                    "baseline_y":
                        baseline[1] if len(baseline) > 1 else None,

                    "baseline_z":
                        baseline[2] if len(baseline) > 2 else None,

                    "filtered_x":
                        filtered[0] if len(filtered) > 0 else None,

                    "filtered_y":
                        filtered[1] if len(filtered) > 1 else None,

                    "filtered_z":
                        filtered[2] if len(filtered) > 2 else None,

                    "roll":
                        debug.get("roll"),

                    "pitch":
                        debug.get("pitch"),

                    "kp1_x":
                        kp1[0] if len(kp1) > 0 else None,

                    "kp1_y":
                        kp1[1] if len(kp1) > 1 else None,

                    "kp1_z":
                        kp1[2] if len(kp1) > 2 else None,

                    "kp2_x":
                        kp2[0] if len(kp2) > 0 else None,

                    "kp2_y":
                        kp2[1] if len(kp2) > 1 else None,

                    "kp2_z":
                        kp2[2] if len(kp2) > 2 else None,

                    "kp3_x":
                        kp3[0] if len(kp3) > 0 else None,

                    "kp3_y":
                        kp3[1] if len(kp3) > 1 else None,

                    "kp3_z":
                        kp3[2] if len(kp3) > 2 else None,
                }

                writer.writerow(row)

        print(
            f"Logged {len(sensors)} sensors "
            f"(cycle={cycle})"
        )

    except Exception as e:

        print(f"ERROR: {e}")


def on_disconnect(client, userdata, rc):

    print(f"Disconnected ({rc})")


# ==========================================================
# MAIN
# ==========================================================

client = mqtt.Client()

client.username_pw_set(
    USERNAME,
    PASSWORD
)

client.on_connect = on_connect
client.on_message = on_message
client.on_disconnect = on_disconnect

print(
    f"Connecting to "
    f"{BROKER_IP}:{BROKER_PORT}"
)

client.connect(
    BROKER_IP,
    BROKER_PORT,
    60
)

client.loop_forever()
