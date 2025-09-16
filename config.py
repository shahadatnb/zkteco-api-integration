import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DEVICE_IP = os.getenv('DEVICE_IP', '192.168.1.201')
    DEVICE_PORT = int(os.getenv('DEVICE_PORT', 4370))
    DEVICE_TIMEOUT = int(os.getenv('DEVICE_TIMEOUT', 5))
    API_ENDPOINT = os.getenv('API_ENDPOINT')
    API_KEY = os.getenv('API_KEY')
    BRANCH_ID = os.getenv('BRANCH_ID')