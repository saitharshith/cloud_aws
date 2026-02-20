import json
import os
import boto3
import uuid
from datetime import datetime

# Initialize Boto3 clients
sfn_client = boto3.client('stepfunctions')
dynamodb_resource = boto3.resource('dynamodb')

# Get environment variables
STATE_MACHINE_ARN = os.environ.get('STATE_MACHINE_ARN')
DYNAMODB_TABLE_NAME = os.environ.get('DYNAMODB_TABLE_NAME')

def lambda_handler(event, context):
    """
    Handles the incoming API Gateway request to start the blog generation workflow.
    """
    try:
        # 1. Parse the blog topic from the request body
        body = json.loads(event.get('body', '{}'))
        blog_topic = body.get('topic')

        if not blog_topic:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing "topic" in request body'})
            }

        # 2. Generate a unique job ID
        job_id = str(uuid.uuid4())
        
        # 3. Create an initial record in the DynamoDB table
        table = dynamodb_resource.Table(DYNAMODB_TABLE_NAME)
        timestamp = datetime.utcnow().isoformat()
        
        table.put_item(
            Item={
                'jobId': job_id,
                'blogTopic': blog_topic,
                'status': 'PENDING',
                'requestTimestamp': timestamp
            }
        )

        # 4. Define the input for the Step Functions execution
        sfn_input = {
            'jobId': job_id,
            'blogTopic': blog_topic
        }

        # 5. Start the Step Functions state machine execution
        sfn_client.start_execution(
            stateMachineArn=STATE_MACHINE_ARN,
            name=job_id,  # Use job_id for idempotency and traceability
            input=json.dumps(sfn_input)
        )

        # 6. Return a 202 Accepted response with the job ID
        return {
            'statusCode': 202,
            'body': json.dumps({
                'message': 'Blog generation process started.',
                'jobId': job_id
            })
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': f'Internal server error: {str(e)}'})
        }
