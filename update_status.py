import json
import os
import boto3
from datetime import datetime

# Initialize Boto3 client for DynamoDB
dynamodb_resource = boto3.resource('dynamodb')

# Get environment variable for the table name
DYNAMODB_TABLE_NAME = os.environ.get('DYNAMODB_TABLE_NAME')

def lambda_handler(event, context):
    """
    Updates the job status to FAILED in DynamoDB when an error occurs in the Step Function.
    """
    try:
        # 1. Extract the jobId and error information from the Step Functions event.
        # When a 'Catch' block is triggered, Step Functions adds an 'errorInfo' object.
        job_id = event.get('jobId')
        error_info = event.get('errorInfo', {})

        if not job_id:
            print("Error: Missing 'jobId' in the event payload.")
            return {'status': 'error', 'message': 'Missing jobId'}

        table = dynamodb_resource.Table(DYNAMODB_TABLE_NAME)
        timestamp = datetime.utcnow().isoformat()

        # 2. Update the item in DynamoDB to set the status to 'FAILED' and record the error details.
        table.update_item(
            Key={'jobId': job_id},
            UpdateExpression="SET #status = :status, errorDetails = :error, completionTimestamp = :ts",
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': 'FAILED',
                ':error': json.dumps(error_info, default=str),  # Convert error object to a JSON string
                ':ts': timestamp
            }
        )

        print(f"✅ Successfully updated job {job_id} to FAILED.")
        return {
            'status': 'success',
            'jobId': job_id
        }

    except Exception as e:
        print(f"❌ Fatal error updating status for jobId {event.get('jobId', 'UNKNOWN')}: {str(e)}")
        raise e
