import pandas as pd  
import paho.mqtt.client as mqtt 
import json 
import time 

df = pd.read_csv("Traffic_Flow_Dataset.csv")  
client = mqtt.Client()
client.connect("localhost", 1883) 
print("Connected to MQTT Broker\n")

for row in df.itertuples():
    message = json.dumps(row._asdict())
    if row.Weather_Condition in ["Rainy", "Foggy"]:
        topic = "traffic/weather"  
    elif row.Traffic_Condition == "High":
        topic = "traffic/congestion" 
    else:
        topic = "traffic/metrics" 
    client.publish(topic, message)
    print(f"Sent to {topic} | Row {row.Index}")
    time.sleep(0.5) 

print("\nAll data sent!")
client.disconnect() 