---
name: aws-grapher
description: Draw AWS architecture diagrams as draw.io (.drawio) XML that follow one fixed house standard (aws4 icons, 240 grid, horizontal spine, colored dashed section outlines, strict solid vs dashed orthogonal connectors), validate them with a script, make faded "focus" copies for section diagrams, and export PNGs. Use for ANY AWS architecture / infrastructure / cloud diagram in draw.io or diagrams.net, including workshop, report and README figures.
---

# aws-grapher

Every AWS diagram follows [references/standard.md](references/standard.md) — the single source of truth modeled on the final ReLoop workshop architecture diagram. Read it before drawing.

## Pick a Reference Example First (Never Draw from Scratch)

Copy the closest validated starter file and adapt its icons, section outlines, and edges so styles, ports, and groupings cannot drift:

| Architecture pattern | Start from this file | What it demonstrates |
|---|---|---|
| **Serverless Web + AI Marketplace** *(default)* | [templates/aws-style-template.drawio](templates/aws-style-template.drawio) | ReLoop workshop standard: Global edge outside Region, 6 colored dashed `sec-*` outlines, all 5 line types (incl. arrowless WAF, 2-way sync, dashed triggers/JWKS, dashed green presigned S3), numbered step badges `①`–`⑩` |
| **VPC 3-Tier Web / Containers** | [examples/vpc-three-tier-ecs.drawio](examples/vpc-three-tier-ecs.drawio) | Route 53 + CloudFront + WAF outside Region; VPC with Public Subnet (ALB) + Private App Subnet (ECS Fargate) + Private Data Subnet (Aurora + ElastiCache); arrowless dashed WAF / ACM / Secrets Manager attachments; dashed ECR pull |
| **Event-Driven Microservices** | [examples/event-driven-microservices.drawio](examples/event-driven-microservices.drawio) | Sync API vs async EventBridge + SQS + DLQ + Step Functions + Lambda workers + DynamoDB + SES + CloudWatch/X-Ray; 5 colored section outlines |
| **Serverless Data Lake & Analytics** | [examples/serverless-data-lake.drawio](examples/serverless-data-lake.drawio) | Streaming ingest (Kinesis → Lambda → S3 Raw), scheduled Glue ETL (EventBridge dashed trigger → S3 Curated), KMS arrowless attachment, Athena 2-way query → QuickSight, CloudWatch/SNS |
| **Enterprise GenAI / RAG Assistant** | [examples/genai-rag-assistant.drawio](examples/genai-rag-assistant.drawio) | Live chat spine (`Users → CloudFront [WAF] → API GW [Cognito] → Lambda ↔ Bedrock / OpenSearch / DynamoDB`) + async document ingestion (`Admin → S3 → Lambda Ingest → OpenSearch`) |

## Workflow

1. **Copy the closest starter** from the table above. Keep its XML draw order (`grp-*` → `sec-*` → `e-*` → icons) and styles intact.
2. **Plan grid & zones before writing XML:**
   - Actors sit **outside** `AWS Cloud` on the left.
   - Global edge (`Route 53`, `CloudFront`, CloudFront `WAF`, `ACM`) sits inside `AWS Cloud` **outside** `Region`.
   - Regional services sit **inside** `Region` (add `VPC` + Public/Private Subnets ONLY for VPC workloads; never for pure serverless).
   - Wrap each logical subsystem of 2+ services in a dashed section outline (`sec-*`) colored with its primary AWS category color, placing the bold title in a clear corner (top-left default; bottom-left or top-right if arrows enter from top).
   - Main request spine = one straight horizontal row on the 240 grid. Max 16 icons (17 for one overview with `--max-icons 17`).
3. **Apply the 5-line solid vs dashed contract (`references/standard.md` §5):**
   - **Solid gray, 1-way** (`#545B64;dashed=0;endArrow=block;endFill=1;`): sync request, forward, origin fetch, one-way write, streaming ingest, logs/metrics/alarm push.
   - **Solid gray, 2-way** (`startArrow=block;startFill=1;endArrow=block;endFill=1;`): sync read/write or request+response (`Lambda ↔ DynamoDB`, `Lambda ↔ Bedrock`, `ECS ↔ Aurora`, `Athena ↔ S3`).
   - **Dashed gray, 1-way** (`#545B64;dashed=1;dashPattern=8 4;endArrow=block;endFill=1;`): JWT/JWKS check, event trigger, EventBridge schedule, async queue/topic handoff, ECR image pull, CI/CD deploy.
   - **Dashed gray, arrowless** (`#545B64;dashed=1;dashPattern=8 4;endArrow=none;endFill=0;`): policy/security/config attachment (`AWS WAF -- CloudFront` `associated web ACL`, `ACM -- CloudFront`, `KMS -- S3`, `Secrets Manager -- ECS`). Never put WAF inline on the spine!
   - **Dashed green** (`#7AA116;dashed=1;dashPattern=8 4;`, 2-way or 1-way): direct client-to-S3 presigned URL bypass.
   - Use `exitDy=36` / `entryDy=36` (1-line label) or `50` (2-line label) on bottom ports (`exitY=1` / `entryY=1`) so vertical arrows clear icon text.
   - Optional numbered step badges (`①`–`⑩`) on primary walkthrough flows; plain labels on control-plane/background arrows.
   - Placeholder account `123456789012` only. No real account IDs, ARNs, domains, or keys.
4. **Validate.** Fix until it prints `OK`:
   ```
   python -B scripts/validate_drawio.py my.drawio
   python -B scripts/validate_drawio.py overview.drawio --max-icons 17
   ```
   The validator checks: uncompressed XML, unique IDs, verified aws4 78×78 icons in official category colors, 10-grid, dashed colored `sec-*` outlines (`fillColor=none`, matching `strokeColor`/`fontColor`, `container=0`), strict 5-type edge rules (orthogonal, color, width 2, `dashPattern`, arrowless = dashed gray, green = dashed, non-empty label, icon endpoints), draw order (`groups → sections → edges → icons`), icon count, and no real 12-digit account IDs.
5. **Section focus diagrams (optional).** Keep one full overview and fade out-of-scope parts to 20%:
   ```
   python -B scripts/focus_view.py overview.drawio section-api.drawio apigw lambda cognito
   ```
   Outer AWS groups (`grp-*`) never fade. Section outlines (`sec-*`) stay solid automatically when they enclose a kept icon, and fade to 20% otherwise. Pass edge IDs too if you want extra edges kept solid.
6. **Export PNG** at 200 %, border 20, with the draw.io desktop CLI:
   ```
   "C:\Program Files\draw.io\draw.io.exe" -x -f png -s 2 -b 20 -o out.png in.drawio
   ```
   (macOS: `/Applications/draw.io.app/Contents/MacOS/draw.io`, Linux: `drawio`.)
7. **Look at the PNG.** Open the exported image and verify: no blank-square icons (wrong `resIcon`), no line crossing an icon or label, section titles sit in clear corners, every arrow type matches its meaning.

## Tests

```
python -B -m unittest discover -s tests -v
```
