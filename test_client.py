from dotenv import load_dotenv

from api_client import ShippingAPIClient

load_dotenv()

client = ShippingAPIClient.from_env()

health = client.health_check()
print("Health check:")
print(health)

payments = client.get_payments_summary()
print("\nPayments summary:")
print(payments)

shipment = client.get_shipment_by_id("SHP-1020")
print("\nShipment details:")
print(shipment)
