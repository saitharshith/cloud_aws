import json
import os
import boto3
from datetime import datetime

# Initialize Boto3 clients
s3_client = boto3.client('s3')
dynamodb_resource = boto3.resource('dynamodb')

# Get environment variables
S3_BUCKET_NAME = os.environ.get('S3_BUCKET_NAME', '').strip()
DYNAMODB_TABLE_NAME = os.environ.get('DYNAMODB_TABLE_NAME', '').strip()

def lambda_handler(event, context):
    """
    Saves the generated blog content to S3 and updates the job status in DynamoDB.
    Works with Step Functions event payloads safely.
    """
    try:
        # 1. Safely extract jobId and generatedBlogContent
        payload = event.get('Payload', event)  # Support Step Functions nested Payloads
        job_id = payload.get('jobId')
        generated_content = payload.get('generatedBlogContent')

        if not job_id or not generated_content:
            raise ValueError("Missing required keys 'jobId' or 'generatedBlogContent' in the event.")

        # 2. Save the generated content to an S3 bucket
        s3_object_key = f"generated-blogs/{job_id}.md"
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=s3_object_key,
            Body=generated_content,
            ContentType='text/markdown'
        )
        
        # 3. Construct the S3 object URL
        s3_url = f"s3://{S3_BUCKET_NAME}/{s3_object_key}"

        # 4. Update the job status in the DynamoDB table
        table = dynamodb_resource.Table(DYNAMODB_TABLE_NAME)
        timestamp = datetime.utcnow().isoformat()
        
        table.update_item(
            Key={'jobId': job_id},
            UpdateExpression="SET #status = :status, s3Url = :s3Url, completionTimestamp = :ts",
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': 'COMPLETED',
                ':s3Url': s3_url,
                ':ts': timestamp
            }
        )

        # 5. Return the S3 URL as the final output of the workflow
        return {
            'statusCode': 200,
            'jobId': job_id,
            's3Url': s3_url
        }

    except Exception as e:
        print(f"Error during persistence for jobId {event.get('jobId', 'UNKNOWN')}: {str(e)}")
        raise e
