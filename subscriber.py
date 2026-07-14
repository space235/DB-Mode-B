import paho.mqtt.client as mqtt
import json
import mysql.connector
from pymongo import MongoClient 
from neo4j import GraphDatabase 

mysql_conn = mysql.connector.connect(host="localhost",user="root",password="",database="traffic_db")

mongo_client = MongoClient("mongodb://localhost:27017/") 
mongo_col = mongo_client["traffic_db"]["data"]

neo_driver = GraphDatabase.driver("bolt://127.0.0.1:7687", auth=("neo4j", "12345678"))

def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    topic = msg.topic 
    print(f"Received from {topic} | Day : {data.get('Day_of_Week')}  | Vehicle_density: {data.get('Vehicle_Density')} | Average Speed: {data.get('Average_Speed'):.2f} | Condition: {data.get('Traffic_Condition')} | Weather: {data.get('Weather_Condition')}")
    if "weather" in topic:
        mongo_col.insert_one(data)
        print(" Saved to MongoDB")
    elif "congestion" in topic:
        with neo_driver.session() as session:  
            session = neo_driver.session()
            session.run("CREATE (r:Road {density: $d, speed: $s, condition: $c})",
                    d=data.get("Vehicle_Density"),
                    s=data.get("Average_Speed"),
                    c=data.get("Traffic_Condition"))
            session.close()
            print("Saved to Neo4j")
    else:
            cur = mysql_conn.cursor() 
            cur.execute("""INSERT INTO traffic_data  
                    (vehicle_density, vehicle_speed, traffic_condition, weather, temperature) 
                    VALUES (%s, %s, %s, %s, %s)""",
                    (data.get("Vehicle_Density"), data.get("Average_Speed"),data.get("Traffic_Condition"),data.get("Weather_Condition"),data.get("Temperature")))
            mysql_conn.commit()
            print("Saved to MySQL")


client = mqtt.Client()
client.connect("localhost", 1883)
client.subscribe("traffic/#")
print("Subscriber is running...")
client.loop_forever()
