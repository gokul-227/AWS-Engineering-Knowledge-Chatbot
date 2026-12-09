import os
import uuid
import boto3
from datetime import datetime

class Logger:
    def __init__(self):
        self.dynamodb = boto3.resource("dynamodb")
        self.sns = boto3.client("sns")
        self.table_name = os.getenv("DYNAMODB_LOG_TABLE")
        self.topic_arn = os.getenv("SNS_TOPIC_ARN")
        self.project = "EngineerGPT"

    def log(self, level, message, details=None):
        timestamp = datetime.utcnow().isoformat()
        log_id = str(uuid.uuid4())
        
        item = {
            "log_id": log_id,
            "timestamp": timestamp,
            "level": level,
            "project": self.project,
            "message": message,
            "details": details or {}
        }
        
        try:
            if self.table_name:
                table = self.dynamodb.Table(self.table_name)
                table.put_item(Item=item)
            
            # Send SNS alert for ERROR level
            if level == "ERROR" and self.topic_arn:
                self.sns.publish(
                    TopicArn=self.topic_arn,
                    Subject=f"ALERT: {self.project} Error",
                    Message=f"Level: {level}\nMessage: {message}\nDetails: {details}\nTime: {timestamp}"
                )
        except Exception as e:
            print(f"Logging failed: {str(e)}")

logger = Logger()
