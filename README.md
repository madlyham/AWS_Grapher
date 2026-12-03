# AWS_Grapher

An AI-agent skill (and plain checklist for people) for drawing **AWS architecture diagrams in draw.io** to one fixed house standard modeled on the ReLoop workshop diagram.

| Part | What it is |
| --- | --- |
| [SKILL.md](SKILL.md) | Workflow & example selector for AI agents (Antigravity / Claude Code / Gemini CLI) |
| [references/standard.md](references/standard.md) | Single source of truth: verified `aws4` icons, global vs regional groups, colored dashed section outlines, 5-type solid vs dashed line contract, XML rules, checklist |
| [templates/aws-style-template.drawio](templates/aws-style-template.drawio) | ReLoop Serverless Web + AI starter template (exact workshop standard: 6 colored section outlines, all 5 line styles, step badges `①`–`⑩`) |
| [examples/vpc-three-tier-ecs.drawio](examples/vpc-three-tier-ecs.drawio) | VPC 3-tier web app (Route 53, CloudFront + WAF + ACM, VPC, Public/Private Subnets, ALB, ECS Fargate, Aurora, ElastiCache, Secrets Manager, ECR) |
| [examples/event-driven-microservices.drawio](examples/event-driven-microservices.drawio) | Event-driven order pipeline (API GW, Cognito, Lambda, EventBridge, SQS + DLQ, Step Functions, DynamoDB, SES, CloudWatch, X-Ray) |
| [examples/serverless-data-lake.drawio](examples/serverless-data-lake.drawio) | Serverless data lake & analytics (Kinesis, Lambda, S3 Raw/Curated, KMS attachment, EventBridge, Glue ETL, Athena, QuickSight, CloudWatch/SNS) |
| [examples/genai-rag-assistant.drawio](examples/genai-rag-assistant.drawio) | Enterprise GenAI / RAG assistant (CloudFront + WAF, Cognito, API GW, Lambda Chat, Bedrock, OpenSearch, DynamoDB, S3 Docs + Lambda Ingest, CloudWatch/SNS) |
| [scripts/validate_drawio.py](scripts/validate_drawio.py) | Enforces the hard rules (icons, category colors, section outlines, solid vs dashed lines, draw order, no real account IDs) |
| [scripts/focus_view.py](scripts/focus_view.py) | Fades everything outside chosen icons/sections to 20 % while keeping outer AWS groups and in-scope section outlines solid |

## Reference Diagram Gallery

### 1. ReLoop Serverless Web + AI Marketplace (Default Template)
Source: [templates/aws-style-template.drawio](templates/aws-style-template.drawio)

![ReLoop Serverless Web + AI Marketplace](templates/aws-style-template.png)

**Focus view (`scripts/focus_view.py` on `lambda`, `s3-photos`, `rek`, `bedrock`):**

![ReLoop AI Processing Focus View](examples/reloop-focus-ai.png)

### 2. VPC 3-Tier Containers (ALB + ECS Fargate + Aurora + ElastiCache)
Source: [examples/vpc-three-tier-ecs.drawio](examples/vpc-three-tier-ecs.drawio)

![VPC 3-Tier Containers](examples/vpc-three-tier-ecs.png)

### 3. Event-Driven Order Pipeline (EventBridge + SQS + Step Functions)
Source: [examples/event-driven-microservices.drawio](examples/event-driven-microservices.drawio)

![Event-Driven Microservices](examples/event-driven-microservices.png)

### 4. Serverless Data Lake & Analytics (Kinesis + Glue + Athena + QuickSight)
Source: [examples/serverless-data-lake.drawio](examples/serverless-data-lake.drawio)

![Serverless Data Lake and Analytics](examples/serverless-data-lake.png)

### 5. Enterprise GenAI / RAG Assistant (Bedrock + OpenSearch + Async Ingestion)
Source: [examples/genai-rag-assistant.drawio](examples/genai-rag-assistant.drawio)

![Enterprise GenAI RAG Assistant](examples/genai-rag-assistant.png)

## Install for an agent

```
git clone https://github.com/madlyham/AWS_Grapher.git ~/.agents/skills/aws-grapher
```

## Use by hand

Needs Python 3.8+ only (no extra packages).

```
python -B scripts/validate_drawio.py my-diagram.drawio
python -B scripts/focus_view.py full.drawio part.drawio apigw lambda cognito
```

`validate_drawio.py` prints `OK`, or one line per problem, and exits 0 / 1, so it also works in CI.

Export PNG (200 %, border 20) with [draw.io desktop](https://github.com/jgraph/drawio-desktop/releases):

```
draw.io -x -f png -s 2 -b 20 -o out.png in.drawio
```

## Tests

```
python -B -m unittest discover -s tests -v
```

## Note

Publish only the placeholder account ID `123456789012`. The validator rejects any other 12-digit number.
