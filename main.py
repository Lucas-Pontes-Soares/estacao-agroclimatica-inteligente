# Projeto do Lucas Pontes Soares - 2° ADS AMS

import network
import time
from machine import Pin, ADC
import dht
import ujson
from umqtt.simple import MQTTClient


# MQTT Server Parameters
MQTT_CLIENT_ID = "micropython-weather-demo"
MQTT_BROKER    = "broker.mqttdashboard.com"
MQTT_USER      = ""
MQTT_PASSWORD  = ""
MQTT_TOPIC     = "LeituraAgro/weather"
MQTT_TOPIC_ALERT = "AlertaAgro/alert"

LED_PIN = 14
LIGHT_SENSOR_PIN = 34

led = Pin(LED_PIN, Pin.OUT)
sensor = dht.DHT22(Pin(15))

light_sensor = ADC(Pin(LIGHT_SENSOR_PIN))
light_sensor.atten(ADC.ATTN_11DB)  
light_sensor.width(ADC.WIDTH_12BIT) 

print("Connecting to WiFi", end="")
sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
sta_if.connect('Wokwi-GUEST', '')
while not sta_if.isconnected():
  print(".", end="")
  time.sleep(0.1)
print(" Connected!")

print("Connecting to MQTT server... ", end="")
client = MQTTClient(MQTT_CLIENT_ID, MQTT_BROKER, user=MQTT_USER, password=MQTT_PASSWORD)
client.connect()

print("Connected!")

temperatura = 0.0
umidade = 0.0
luminosidade = 0

prev_weather = ""
prev_alert = ""

while True:
  print("Measuring weather conditions... ", end="")
  sensor.measure() 

  temperatura = round(sensor.temperature(), 1)
  umidade = round(sensor.humidity(), 1)
  luminosidade = light_sensor.read()  

  print("Temperatura:", temperatura, "°C")
  print("Umidade:", umidade, "%")
  print("Luminosidade:", luminosidade)

  if umidade < 40:
    led.value(1)
  else:
    led.value(0)
    
  if temperatura > 40:
    messageAlert = ujson.dumps({
      "Alerta: temperatura alta": "acima de 40 graus",
      "Temperatura atual": temperatura,
    })

    if messageAlert != prev_alert:
      print("Alert!")
      print("Reporting alert to MQTT topic {}: {}".format(MQTT_TOPIC_ALERT, messageAlert))
      client.publish(MQTT_TOPIC_ALERT, messageAlert)
      prev_alert = messageAlert

  message = ujson.dumps({
    "temp": temperatura,
    "humidity": umidade,
    "luminosity": luminosidade
  })
  if message != prev_weather:
    print("Updated!")
    print("Reporting to MQTT topic {}: {}".format(MQTT_TOPIC, message))
    client.publish(MQTT_TOPIC, message)
    prev_weather = message
  else:
    print("No change")
    
  time.sleep(5)
