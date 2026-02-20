# Automated Blog Generation and Deployment System

A fully serverless, asynchronous orchestration framework designed to handle long-running Generative AI workloads using a buffered request-response pattern. This system bridges the gap between synchronous API limits and the variable execution times of Large Language Models (LLMs).

## 🚀 Overview

Traditional serverless APIs often time out when waiting for AI models to generate long-form content. This project implements a **Stateful Workflow Orchestrator** using **AWS Step Functions** to decouple job submission from content generation, ensuring high resilience and cost efficiency.

### Key Features

* **Asynchronous Processing**: Immediate HTTP 202 acknowledgment to the user, with backend processing handled in the background.
* **Fault Tolerance**: Declarative retry mechanisms and exponential backoff managed at the workflow level.
* **Cost-Efficient**: Pay-per-use architecture with no idle resource overhead.
* **Auditability**: Complete execution state tracking in DynamoDB and S3.

## 🏗️ Architecture

The system is divided into two primary layers:

### 1. Synchronous Ingestion Layer

* **Amazon API Gateway**: Receives the blog topic via a JSON payload.
* **Initiator Lambda**: Validates input, generates a unique `jobId`, registers the task in **DynamoDB** as `PENDING`, and triggers the workflow.

### 2. Asynchronous Orchestration Core

* **AWS Step Functions**: Coordinates the sequence of tasks.
* **Amazon Bedrock**: Executes the LLM inference to generate the blog.
* **SaveBlogFunction**: Persists the generated content to **Amazon S3** and updates the job status to `COMPLETED`.

---

## 📊 Performance & Cost Analysis

The system was evaluated over 35 experimental runs to validate its efficiency.

### Latency Metrics

Generative inference was identified as the dominant contributor to overall latency, while the orchestration overhead remained stable.

| Metric | Value (Seconds) |
| --- | --- |
| **Average Latency** | 3.2857 |
| **Median Latency** | 3.0662 |
| **Minimum Latency** | 2.6925 |
| **Maximum Latency** | 5.7798 |

### Service-Wise Cost Breakdown

The total cost per job is approximately **USD 0.00023272**, confirming the economic viability of the serverless model.

| Service Component | Metric | Usage | Cost (USD) |
| --- | --- | --- | --- |
| **AWS Lambda** | GB-seconds | 0.7473 GB-s | 0.00001246 |
| **AWS Step Functions** | Transitions | 3 | 0.000075 |
| **Amazon Bedrock** | Input Tokens | 333 | 0.00001998 |
| **Amazon Bedrock** | Output Tokens | 522 | 0.000125 |
| **Total per Job** | — | — | **0.00023272** |

---

## 🛠️ Tech Stack

* **Compute**: AWS Lambda
* **Orchestration**: AWS Step Functions
* **AI Inference**: Amazon Bedrock
* **Database**: Amazon DynamoDB
* **Storage**: Amazon S3
* **API Management**: Amazon API Gateway

---
