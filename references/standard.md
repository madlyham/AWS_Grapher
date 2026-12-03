# AWS Architecture Diagram Standard (draw.io)

Updated Dec 2026 · ReLoop Workshop House Standard

Rules for every AWS architecture diagram in the series, modeled directly on the final ReLoop workshop diagram. Goal: draw.io XML that opens clean, needs no hand-fixing, and leaves zero room for style drift or hallucinated shapes/lines. Rules marked **MUST** are hard rules enforced by `scripts/validate_drawio.py`.

## 1. Icons

- **MUST** use only draw.io's official AWS4 library (`mxgraph.aws4`, verified against `Sidebar-AWS4.js`). No generic shapes, clipart, emoji, `mxgraph.aws3`, or other icon packs.
- AWS services use the **resource icon**: `shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.<name>;` at **78 × 78**, `aspect=fixed`. Colored square tile, white glyph.
- External actors use the dark AWS general icons with no tile, fill `#232F3D`: `users` (78 × 78), `user` (78 × 78), `client` (laptop, 78 × 76).
- One icon per resource. The same service used twice gets two icons with a role in parentheses: `Amazon S3 (website)`, `Amazon S3 (photos)`, `AWS Lambda (API)`, `AWS Lambda (Post-confirm)`.
- **MUST** use the icon's official AWS category fill color from the table below. Never invent custom colors.
- An icon that renders as a blank square has a wrong `resIcon` name. Only pick names from the verified table below or verify in `Sidebar-AWS4.js`.

### Verified icon names (`Sidebar-AWS4.js`)

| Service | `resIcon` | Category | Fill |
| --- | --- | --- | --- |
| AWS Lambda | `lambda` | Compute | `#ED7100` |
| Amazon EC2 | `ec2` | Compute | `#ED7100` |
| AWS Fargate / ECS / ECR | `fargate` / `ecs` / `ecr` | Containers | `#ED7100` |
| AWS App Runner | `app_runner` | Compute | `#ED7100` |
| Amazon S3 | `s3` | Storage | `#7AA116` |
| Amazon EFS / EBS | `elastic_file_system` / `elastic_block_store` | Storage | `#7AA116` |
| AWS IoT Core | `iot_core` | IoT | `#7AA116` |
| Amazon DynamoDB | `dynamodb` | Database | `#C925D1` |
| Amazon RDS / Aurora | `rds` / `aurora` | Database | `#C925D1` |
| Amazon ElastiCache | `elasticache` | Database | `#C925D1` |
| Amazon CloudFront | `cloudfront` | Networking | `#8C4FFF` |
| Amazon API Gateway | `api_gateway` | Networking | `#8C4FFF` |
| Elastic Load Balancing (ALB/NLB) | `elastic_load_balancing` | Networking | `#8C4FFF` |
| Amazon Route 53 | `route_53` | Networking | `#8C4FFF` |
| Amazon Kinesis Data Streams | `kinesis_data_streams` | Analytics | `#8C4FFF` |
| Amazon Athena / AWS Glue | `athena` / `glue` | Analytics | `#8C4FFF` |
| Amazon OpenSearch Service | `elasticsearch_service` | Analytics | `#8C4FFF` |
| Amazon QuickSight | `quicksight` | Analytics | `#8C4FFF` |
| AWS WAF / Shield | `waf` / `shield` | Security | `#DD344C` |
| Amazon Cognito | `cognito` | Security | `#DD344C` |
| AWS IAM | `identity_and_access_management` | Security | `#DD344C` |
| AWS KMS | `key_management_service` | Security | `#DD344C` |
| AWS Secrets Manager | `secrets_manager` | Security | `#DD344C` |
| AWS Certificate Manager (ACM) | `certificate_manager_3` | Security | `#DD344C` |
| AWS Amplify / AppSync | `amplify` / `appsync` | Front-end web & mobile | `#DD344C` |
| Amazon SES | `simple_email_service` | Business apps | `#DD344C` |
| Amazon EventBridge | `eventbridge` | App integration | `#E7157B` |
| Amazon SQS / SNS | `sqs` / `sns` | App integration | `#E7157B` |
| AWS Step Functions | `step_functions` | App integration | `#E7157B` |
| Amazon CloudWatch | `cloudwatch_2` | Management | `#E7157B` |
| AWS CloudTrail | `cloudtrail` | Management | `#E7157B` |
| AWS Systems Manager | `systems_manager` | Management | `#E7157B` |
| AWS X-Ray | `xray` | Developer tools | `#C925D1` |
| AWS CodePipeline | `codepipeline` | Developer tools | `#C925D1` |
| Amazon Rekognition | `rekognition_2` | AI / ML | `#01A88D` |
| Amazon Bedrock | `bedrock` | AI / ML | `#01A88D` |
| Amazon SageMaker | `sagemaker` | AI / ML | `#01A88D` |

### Category colors (icon fill & section outlines)

| Category | Hex |
| --- | --- |
| Compute, Containers | `#ED7100` |
| Storage, IoT | `#7AA116` |
| Database, Developer tools | `#C925D1` |
| Networking & Content Delivery, Analytics | `#8C4FFF` |
| Security / Identity / Compliance, Front-end web & mobile, Business apps | `#DD344C` |
| Application Integration, Management & Governance | `#E7157B` |
| AI / ML | `#01A88D` |

## 2. Containers: Outer AWS Groups & Section Outlines

Every diagram uses up to **two** container layers, drawn in strict order before edges and icons:

### 2.1 Outer AWS structural groups (`grp-*`, official `mxgraph.aws4.group`)

- Nesting order: **AWS Cloud** → **Region** → (only if VPC-based) **VPC** → **Public / Private Subnets**.
- **Global vs Regional placement rule:** Global services (`Route 53`, `CloudFront`, CloudFront-scoped `AWS WAF`, `ACM` for CloudFront) sit inside **AWS Cloud** but **OUTSIDE** the `Region` box. Regional services (`S3`, `Cognito`, `API Gateway`, `Lambda`, `DynamoDB`, `ECS`, `RDS`, `Bedrock`, `CloudWatch`, etc.) sit **INSIDE** the `Region` box.
- A pure serverless architecture gets **no VPC box**. Draw VPC + subnets only when resources live inside a VPC (ALB, EC2, ECS Fargate, RDS/Aurora, ElastiCache, NAT Gateway).
- Verified `grIcon` styles (`Sidebar-AWS4.js`):
  - **AWS Cloud (`grp-cloud`):** `grIcon=mxgraph.aws4.group_aws_cloud_alt`, solid line `#232F3E`, `fillColor=none`. Header: `AWS Cloud — account 123456789012` (or `AWS Cloud`).
  - **Region (`grp-region`):** `grIcon=mxgraph.aws4.group_region`, dashed line `#00A4A6`, `fillColor=none`, teal header text. Header: `Region ap-southeast-1 (Singapore)`.
  - **VPC (`grp-vpc`):** `grIcon=mxgraph.aws4.group_vpc2`, solid line `#8C4FFF`, `fillColor=none`, purple header text. Header: `VPC (10.0.0.0/16)`.
  - **Public subnet (`grp-pub-*`):** `grIcon=mxgraph.aws4.group_security_group;grStroke=0;`, solid line `#7AA116`, fill `#F2F6E8`, green header `#248814`.
  - **Private subnet (`grp-priv-*`):** `grIcon=mxgraph.aws4.group_security_group;grStroke=0;`, solid line `#00A4A6`, fill `#E6F6F7`, teal header `#00A4A6`.
- Group headers: Helvetica 14 bold, top-left, `spacingLeft=30` so text clears the group icon.
- **MUST** use placeholder account ID `123456789012` (or omit account ID). Never show a real 12-digit AWS account ID, ARN, domain, or key.
- External actors (`Users`, `Admin`, `Developer`, `IoT devices`) sit **outside** the `AWS Cloud` box, on the left.

### 2.2 Functional section outlines (`sec-*`, ReLoop workshop standard)

Functional section outlines divide a diagram into scannable subsystems (matching workshop chapters or architectural domains) without heavy shaded boxes:

- **MUST** use id prefix `sec-` (e.g., `sec-edge`, `sec-auth`, `sec-api`, `sec-data`, `sec-ai`, `sec-mon`).
- **MUST** be a rectangular dashed outline with **transparent background**: `rounded=0;whiteSpace=wrap;html=1;fillColor=none;dashed=1;dashPattern=6 4;strokeWidth=1.5;container=0;pointerEvents=0;collapsible=0;recursiveResize=0;`.
- **MUST** color BOTH border (`strokeColor`) and title (`fontColor`) with the **same official AWS category color** matching the primary service in that section:
  - `Global edge` / `Routing & CDN` / `Analytics & BI` → `#8C4FFF`
  - `Sign-up & sign-in` / `Auth & secrets` → `#DD344C`
  - `API backend` / `Compute tier` / `Worker tier` → `#ED7100`
  - `Data lake` / `Static & object storage` → `#7AA116`
  - `Data storage` / `Database tier` → `#C925D1`
  - `AI processing` / `RAG & inference` → `#01A88D`
  - `Event routing` / `Monitoring & alerts` → `#E7157B`
- **Title placement** (`fontFamily=Helvetica;fontSize=12;fontStyle=1;`): place the bold label in a **clear corner** so arrows never cross it:
  - Default: top-left (`verticalAlign=top;align=left;spacingLeft=8;spacingTop=4;`).
  - When arrows enter from above: bottom-left (`verticalAlign=bottom;align=left;spacingLeft=8;spacingBottom=4;`) — e.g., `API backend`, `Data storage` in ReLoop.
  - When arrows enter from top-left: top-right (`verticalAlign=top;align=right;spacingRight=8;spacingTop=4;`) — e.g., `Monitoring & alerts` in ReLoop.
- **Geometry:** `x`, `y`, `width`, `height` MUST all be multiples of 10. Leave at least 30–40 px padding around contained icons and their bottom labels. Never overlap two section outlines.
- **When to outline:** Wrap groups of **2+ related icons** belonging to a logical stage or workshop section. Standalone helper icons (e.g., `Amazon S3 (website)`, `Amazon EventBridge`) may sit cleanly outside section outlines.
- **Focus view (`focus_view.py`):** Outer AWS structural groups (`grp-*`) NEVER fade. Section outlines (`sec-*`) stay solid automatically when they enclose a kept icon (or are passed explicitly); out-of-focus section outlines fade to 20% opacity.

## 3. Layout and Spacing

- Grid 10. Every coordinate is a multiple of 10.
- **Column pitch 240** (162 clear between 78-wide icons). **Row pitch 240** (or 220–260 when accommodating section titles and horizontal routing lanes).
- Flow reads **left to right**.
- **Spine:** the main synchronous request path sits on one straight horizontal row (e.g., `Users → CloudFront → API Gateway → Lambda → S3`).
- Row order, top to bottom:
  1. Presigned/bypass lane & identity/auth above the spine (`Cognito`, `Post-confirm`, `WAF`).
  2. Main request spine (`Users → CloudFront → API Gateway/ALB → Lambda/ECS → Data`).
  3. Supporting origin, async/event triggers & AI processing below the spine (`S3 website`, `EventBridge`, `SQS`, `Rekognition`, `Bedrock`).
  4. Monitoring & alerts at the bottom (`CloudWatch → SNS`, `X-Ray`).
- Size limit: max **16 icons** (or 17 for one full-system overview with `--max-icons 17`). Larger systems split into two diagrams.
- Clearances: ≥ 30 px between a line and any icon it does not connect to; ≥ 30 px between parallel lines. Lines never run through icons, and two lines never share the exact same track.

## 4. Icon Labels

- Under the icon, centered, Helvetica 12, color `#232F3E`, `labelBackgroundColor=#FFFFFF`.
- Line 1: official service name + role in parentheses when needed: `Amazon S3 (photos)`, `AWS Lambda (API)`.
- Optional lines 2–3: concise key settings separated by `·`: `Node.js 22 · arm64`, `on-demand · PITR · TTL`. Keep labels crisp (1–2 lines for clean workshop overview diagrams; max 3 lines, ~30 chars/line, explicit `&lt;br&gt;` breaks).
- **MUST** be English.

## 5. Connectors — Solid vs Dashed Line Contract (ReLoop Standard)

Every edge **MUST** be orthogonal (`edgeStyle=orthogonalEdgeStyle;rounded=1;`), `strokeWidth=2`, `labelBackgroundColor=#FFFFFF`, `fontFamily=Helvetica;fontSize=11;fontColor=#232F3E;`, with `source` and `target` pointing to icon/actor IDs (never groups or section outlines).

### 5.1 The 5 exact line types (do not invent others)

| # | Visual Line Type | Required XML Style Attributes | Exact Meaning (When to Use) | Concrete Examples |
|---|---|---|---|---|
| **1** | **Solid gray, one-way** | `strokeColor=#545B64;dashed=0;endArrow=block;endFill=1;endSize=6;` | Synchronous request, proxy forward, origin fetch, one-way write, streaming ingest, telemetry/alert push | `Users → CloudFront` (`HTTPS (TLS)`), `CloudFront → S3` (`static files (OAC)`), `Users → Cognito` (`sign up / sign in`), `CloudFront → API GW`, `API GW → Lambda`, `Lambda → DynamoDB` (`create profile`), `Lambda → CloudWatch` (`logs & metrics`), `CloudWatch → SNS` (`alarm → email Admin`) |
| **2** | **Solid gray, two-way (bidirectional)** | `strokeColor=#545B64;dashed=0;startArrow=block;startFill=1;startSize=6;endArrow=block;endFill=1;endSize=6;` | Synchronous **read/write** or **request + structured response** call where the caller directly waits for and consumes returned data | `Lambda ↔ DynamoDB` (`read/write`), `Lambda ↔ S3 (photos)` (`presign & tag`), `Lambda ↔ Rekognition` (`image moderation`), `Lambda ↔ Bedrock` (`AI analysis + Guardrail`), `ECS ↔ Aurora` (`SQL read/write`), `Athena ↔ S3` (`SQL query`) |
| **3** | **Dashed gray, one-way (arrow)** | `strokeColor=#545B64;dashed=1;dashPattern=8 4;endArrow=block;endFill=1;endSize=6;` | **Control-plane lookup, event trigger, schedule, async handoff, image pull, or deploy** — NOT a direct sync user request hop | `API GW → Cognito` (`verify JWT (JWKS)`), `Cognito → Lambda` (`post-confirmation trigger`), `EventBridge → Lambda` (`expire listings every 15 min`), `S3 → Lambda` (`object-created trigger`), `SQS → Lambda` (`poll batch`), `ECR → ECS` (`pull image`), `Dev → S3` (`terraform apply`) |
| **4** | **Dashed gray, arrowless** | `strokeColor=#545B64;dashed=1;dashPattern=8 4;endArrow=none;endFill=0;` | **Policy, security, or config attachment (association)** — attached to a resource, NOT a traffic hop | `AWS WAF (web) -- CloudFront` (`associated web ACL`), `ACM -- CloudFront` (`TLS certificate`), `AWS KMS -- S3` (`SSE-KMS key`), `Secrets Manager -- ECS` (`DB credentials`) |
| **5** | **Dashed green, two-way (or one-way)** | `strokeColor=#7AA116;dashed=1;dashPattern=8 4;startArrow=block;startFill=1;startSize=6;endArrow=block;endFill=1;endSize=6;` *(drop `startArrow`/`startFill` if upload-only or download-only)* | **Direct client-to-storage bypass** (presigned URL upload/view directly to S3, bypassing API Gateway and compute) | `Users ↔ S3 (photos)` (`upload / view photos (presigned URL)`) |

### 5.2 Anti-hallucination rules for lines

- **Never put WAF inline on the traffic spine with an unlabeled solid arrow.** Place `AWS WAF` above `CloudFront` / `ALB` / `API Gateway` and attach it with a **dashed gray arrowless line** (`endArrow=none;endFill=0;dashed=1;dashPattern=8 4;`) labeled `associated web ACL`.
- **Never use solid lines for attachments (`endArrow=none`), triggers, schedules, or JWT verification.** Validator rejects solid arrowless lines and dashed lines missing `dashPattern`.
- **Never use green (`#7AA116`) for anything except direct client-to-storage presigned paths**, and green lines **MUST** be dashed.
- **Every edge MUST have a non-empty label** (lowercase verb phrase, ≤ 6 words, plain text or numbered step badge + label).

### 5.3 Numbered step badges (optional — standard for workshop / walkthrough diagrams)

For walkthrough or workshop overview diagrams where the text walks through numbered flows (`Arrows 1 → 10`), prefix primary flow labels with a dark pill badge, and leave background/control-plane arrows plain text:

```xml
value="&lt;span style=&quot;background-color:#232F3E;color:#ffffff;font-weight:bold;font-size:15px;border-radius:12px;padding:1px 7px;&quot;&gt;1&lt;/span&gt; HTTPS (TLS)"
```

### 5.4 Ports, waypoints & bottom-label clearance

- Always set explicit ports (`exitX/exitY`, `entryX/entryY`, `exitPerimeter=0;entryPerimeter=0;`). Left-to-right links use right (`1, 0.5`) → left (`0, 0.5`).
- **Bottom-port clearance (ReLoop fix):** Because icon labels sit directly below the 78 × 78 tile, any edge exiting or entering the **bottom** of an icon (`exitY=1` or `entryY=1`) SHOULD add `exitDy=36` / `entryDy=36` (1-line label) or `exitDy=50` / `entryDy=50` (2-line label) so the arrow starts/ends cleanly below the text instead of cutting across the icon's name.
- Multiple edges on one side of an icon: spread across `0.25 / 0.5 / 0.75` (or `0.25 / 0.75`).
- Long bypass loops (e.g., `Users ↔ S3 (photos)`) travel in a dedicated top lane (`y = 110..120`, clear of headers and icons) using explicit `<Array as="points"><mxPoint .../></Array>`.
- Max 2 bends per normal line, 3 for a top/side bypass loop. Cross only at 90° if unavoidable.

## 6. Look

- White background (`#FFFFFF`). No shadows, gradients, sketch mode, or filled boxes behind icons (except official VPC Public/Private Subnets).
- Allowed colors: the 7 category fills, `#232F3E` (text, AWS Cloud, step badge), `#545B64` (lines), `#00A4A6` (Region, Private subnet), `#7AA116` (presigned line, Public subnet), `#248814` (Public subnet header), `#F2F6E8` / `#E6F6F7` (subnet fills). Nothing else.
- One font: Helvetica (`14` bold outer group headers, `12` bold section outline titles, `12` regular icon labels, `11` regular line labels).
- Export: PNG, zoom 200 %, white background, border 20.

## 7. XML Rules

- Plain uncompressed `<mxfile><diagram><mxGraphModel>`. Root cells `id="0"` and `id="1" parent="0"`.
- Every cell uses `parent="1"` with absolute coordinates. Both outer groups and section outlines are visual frames only (`container=0;pointerEvents=0;`). This eliminates relative-coordinate drift.
- **Strict XML draw order:**
  1. **Outer AWS structural groups** (`grp-*`)
  2. **Functional section outlines** (`sec-*`)
  3. **Connectors / edges** (`e-*`)
  4. **Icons and actors** (`act-*`, service IDs)
- IDs are short, unique kebab-case: `grp-cloud`, `grp-region`, `grp-vpc`, `sec-edge`, `sec-api`, `e-https`, `e-waf`, `act-users`, `cf`, `apigw`, `lambda`.
- `html=1` on every cell. Escape `&`, `<`, `>`, `"` inside XML attributes (`<br>` → `&lt;br&gt;`).

## 8. Copy-Ready Style Snippets

Service icon (swap `fillColor` and `resIcon` from §1):

```
sketch=0;points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];outlineConnect=0;fontColor=#232F3E;fillColor=#ED7100;strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontFamily=Helvetica;fontSize=12;fontStyle=0;labelBackgroundColor=#FFFFFF;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.lambda;
```

Actor (swap `users` for `user` or `client`):

```
sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=#232F3D;strokeColor=none;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontFamily=Helvetica;fontSize=12;fontStyle=0;labelBackgroundColor=#FFFFFF;aspect=fixed;pointerEvents=1;shape=mxgraph.aws4.users;
```

AWS Cloud outer group:

```
outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontFamily=Helvetica;fontSize=14;fontStyle=1;container=0;pointerEvents=0;collapsible=0;recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud_alt;verticalAlign=top;align=left;spacingLeft=30;fillColor=none;strokeColor=#232F3E;fontColor=#232F3E;dashed=0;
```

Region outer group: swap `grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fontColor=#00A4A6;dashed=1;`

VPC outer group: swap `grIcon=mxgraph.aws4.group_vpc2;strokeColor=#8C4FFF;fontColor=#8C4FFF;dashed=0;`

Public subnet outer group: swap `grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#7AA116;fillColor=#F2F6E8;fontColor=#248814;dashed=0;`

Private subnet outer group: swap `grIcon=mxgraph.aws4.group_security_group;grStroke=0;strokeColor=#00A4A6;fillColor=#E6F6F7;fontColor=#00A4A6;dashed=0;`

Functional section outline (`sec-*`, swap `#8C4FFF` to the section's AWS category color, adjust `verticalAlign` / `align` to a clear corner):

```
rounded=0;whiteSpace=wrap;html=1;fillColor=none;dashed=1;dashPattern=6 4;strokeWidth=1.5;strokeColor=#8C4FFF;fontColor=#8C4FFF;fontFamily=Helvetica;fontSize=12;fontStyle=1;container=0;pointerEvents=0;collapsible=0;recursiveResize=0;verticalAlign=top;align=left;spacingLeft=8;spacingRight=8;spacingTop=4;spacingBottom=4;
```

1. Solid gray, one-way (sync request / forward / write / logs):

```
edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#545B64;strokeWidth=2;dashed=0;endArrow=block;endFill=1;endSize=6;fontFamily=Helvetica;fontSize=11;fontColor=#232F3E;labelBackgroundColor=#FFFFFF;
```

2. Solid gray, two-way (sync read/write or request/response): add `startArrow=block;startFill=1;startSize=6;`

3. Dashed gray, one-way (JWT verify / trigger / schedule / async / deploy): swap `dashed=0;` → `dashed=1;dashPattern=8 4;`

4. Dashed gray, arrowless (WAF / KMS / ACM / Secrets Manager attachment): swap `dashed=0;endArrow=block;endFill=1;endSize=6;` → `dashed=1;dashPattern=8 4;endArrow=none;endFill=0;`

5. Dashed green, two-way (presigned direct client-to-S3): swap `strokeColor=#545B64;dashed=0;` → `strokeColor=#7AA116;dashed=1;dashPattern=8 4;startArrow=block;startFill=1;startSize=6;`

## 9. Checklist Before Posting

- [ ] Copied the closest starter from `templates/` or `examples/` (never drawn from scratch)
- [ ] Only verified `mxgraph.aws4` icons in their official AWS category color
- [ ] Global services (`Route 53`, `CloudFront`, CloudFront `WAF`) sit outside `Region`; regional services inside `Region`
- [ ] Every logical subsystem of 2+ services has a dashed `sec-*` outline in its matching AWS category color, with title in a clear corner
- [ ] Every line obeys the 5-type solid vs dashed contract (WAF/KMS/ACM/Secrets Manager attached via arrowless dashed gray; triggers/JWKS/schedules dashed gray; sync 1-way/2-way solid gray; presigned bypass dashed green)
- [ ] Bottom-port arrows use `exitDy`/`entryDy` so they clear icon labels; no line runs through an icon
- [ ] XML draw order: outer groups → section outlines → edges → icons
- [ ] Placeholder account `123456789012` only; `validate_drawio.py` prints `OK`
- [ ] Exported PNG at 200 %, white background, visually checked

## 10. Reuse Prompt

> Draw the architecture for \<service / use case> as draw.io XML using the `aws-grapher` skill. Start from the closest file in `templates/` or `examples/`. Follow `references/standard.md` strictly: verified aws4 icons (78 × 78), global services outside Region, colored dashed `sec-*` section outlines, the 5-type solid vs dashed line contract (arrowless dashed gray for attachments, dashed gray arrow for triggers/JWKS/schedules, solid gray 1-way/2-way for sync flows, dashed green for presigned S3), bottom-port label clearance, and `groups → sections → edges → icons` XML order. Validate with `scripts/validate_drawio.py`.
