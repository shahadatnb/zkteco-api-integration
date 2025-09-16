import time
import logging
from zk import ZK
from config import Config
import requests
import json
from typing import Dict, Any

# লগিং কনফিগারেশন
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('attendance.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AttendanceAPI:
    def __init__(self, endpoint: str, api_key: str):
        self.endpoint = endpoint
        self.api_key = api_key
    
    def send_attendance(self, data: Dict[str, Any]) -> bool:
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        try:
            response = requests.post(
                self.endpoint,
                data=json.dumps(data),
                headers=headers,
                timeout=5
            )
            response.raise_for_status()
            logger.info(f"API Response: {response.status_code} - {response.text}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"API Error: {e}")
            return False

def process_attendance(attendance) -> Dict[str, Any]:
    """অ্যাটেন্ডেন্স ডাটা প্রসেস করে API-ফ্রেন্ডলি ফরম্যাটে রূপান্তর"""
    punch_status = {
        0: "Check-in",
        1: "Check-out",
        2: "Break-Out",
        3: "Break-In",
        4: "Overtime-In",
        5: "Overtime-Out"
    }
    
    return {
        'user_id': attendance.user_id,
        'timestamp': attendance.timestamp.isoformat(),
        'status': punch_status.get(attendance.punch, "Unknown"),
        'device_ip': Config.DEVICE_IP,
        'branch_id': Config.BRANCH_ID
        #'verify_type': "Fingerprint" #if attendance.verify_type == 1 else "Card" if attendance.verify_type == 2 else "Other"
    }

def main():
    config = Config()
    api = AttendanceAPI(config.API_ENDPOINT, config.API_KEY)
    
    # ZKTeco ডিভাইস কানেকশন
    zk = ZK(
        ip=config.DEVICE_IP,
        port=config.DEVICE_PORT,
        timeout=config.DEVICE_TIMEOUT,
        password=0,  # ডিভাইস পাসওয়ার্ড যদি থাকে
        force_udp=False,
        ommit_ping=False
    )
    
    conn = None
    try:
        # ডিভাইসে কানেক্ট করুন
        conn = zk.connect()
        logger.info("ডিভাইসে সফলভাবে কানেক্ট হয়েছে")
        
        # রিয়েল-টাইম অ্যাটেন্ডেন্স মনিটরিং শুরু করুন
        logger.info("অ্যাটেন্ডেন্স লগ মনিটরিং শুরু হয়েছে... Ctrl+C চেপে বন্ধ করুন")
        
        for attendance in conn.live_capture():
            if attendance:
                processed_data = process_attendance(attendance)
                logger.info(f"নতুন অ্যাটেন্ডেন্স: {processed_data}")
                
                # API তে ডাটা পাঠান
                if not api.send_attendance(processed_data):
                    logger.warning("API তে ডাটা পাঠাতে ব্যর্থ, রিট্রাই করছি...")
                    time.sleep(2)
                    api.send_attendance(processed_data)  # একবার রিট্রাই
    
    except KeyboardInterrupt:
        logger.info("\nব্যবহারকারীর দ্বারা প্রোগ্রাম বন্ধ করা হচ্ছে...")
    except Exception as e:
        logger.error(f"একটি এরর ঘটেছে: {e}", exc_info=True)
    finally:
        if conn:
            conn.disconnect()
            logger.info("ডিভাইস থেকে ডিসকানেক্ট করা হয়েছে")

if __name__ == "__main__":
    main()