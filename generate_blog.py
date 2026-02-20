import json
import boto3

# Initialize the Bedrock Runtime client
bedrock_runtime_client = boto3.client('bedrock-runtime')

# Configuration for the Bedrock model
MODEL_ID = 'amazon.nova-lite-v1:0'
MAX_TOKENS = 4000
TEMPERATURE = 0.7

def lambda_handler(event, context):
    """
    Generates blog content using Amazon Nova Lite based on the provided topic.
    """
    try:
        # 1. Extract jobId and blogTopic from the Step Functions event
        job_id = event['jobId']
        blog_topic = event['blogTopic']

        # 2. Construct a detailed prompt for the foundation model
        system_prompt = (
            "You are an expert content writer specializing in creating high-quality, engaging, "
            "and SEO-optimized blog posts. Your task is to write a comprehensive, well-structured "
            "blog post that educates, informs, and captivates readers.\n\n"
            "The blog post must follow these requirements:\n"
            "1. **Title**: Craft a compelling, attention-grabbing title that includes the main topic keyword.\n"
            "2. **Introduction**: Write an engaging introduction that hooks the reader, provides context, "
            "and clearly states what the article will cover.\n"
            "3. **Body Sections**: Include at least three main sections, each with a clear, descriptive heading. "
            "Use bullet points, numbered lists, and subheadings where appropriate to improve readability.\n"
            "4. **Conclusion**: Summarize key takeaways in a concise and actionable manner.\n\n"
            "Additional instructions:\n"
            "- Keep the language simple and easy to understand for non-experts.\n"
            "- Word count: 800–1000 words.\n"
            "- Formulas should be properly formatted and easily readable by the user.\n"
            "- Use a mix of technical and practical language.\n"
            "- Use a consistent style throughout the blog post.\n"
            "- Avoid using technical jargon.\n"
            "- Tone: Professional, approachable, and informative.\n"
            "- Format: Markdown with headings (#, ##, ###), bold/italic where appropriate, "
            "bullet points, and short paragraphs.\n"
            "- SEO: Naturally include the main topic keyword and related terms throughout the content.\n"
            "- Avoid repetition, placeholder text, or irrelevant information.\n"
            "- Ensure logical flow and smooth transitions between sections.\n\n"
            "Your output should be **only the Markdown content** of the blog post, ready to publish."
            )


        user_prompt = f"Write a blog post about the topic: \"{blog_topic}\"."

        # 3. Prepare the request body in Nova Lite format
        request_body = {
            "schemaVersion": "messages-v1",
            "messages": [
                {"role": "user", "content": [{"text": user_prompt}]}
            ],
            "system": [
                {"text": system_prompt}
            ],
            "inferenceConfig": {
                "maxTokens": MAX_TOKENS,
                "temperature": TEMPERATURE,
                "topP": 0.9
            }
        }

        # 4. Invoke the Bedrock model
        response = bedrock_runtime_client.invoke_model(
            modelId=MODEL_ID,
            body=json.dumps(request_body),
            contentType='application/json',
            accept='application/json'
        )

        # 5. Parse the response to extract the generated content
        response_body = json.loads(response['body'].read())
        generated_blog_content = (
            response_body.get("output", {})
            .get("message", {})
            .get("content", [{}])[0]
            .get("text", "")
        )

        # 6. Return the result to the Step Functions state machine
        return {
            'jobId': job_id,
            'blogTopic': blog_topic,
            'generatedBlogContent': generated_blog_content
        }

    except Exception as e:
        print(f"Error during blog generation for jobId {event.get('jobId', 'UNKNOWN')}: {str(e)}")
        raise e
