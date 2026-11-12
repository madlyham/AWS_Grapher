# AWS Architecture Diagram Standard (draw.io)

Nov 12, 2026 · @Quang

Rules for every AWS architecture diagram in the series, taken from the ReLoop sample. Goal: draw.io XML that opens clean, matches the sample's look, and needs no hand-fixing. Rules marked **MUST** are hard rules; everything else is the default.

## 1. Icons

- **MUST** use only the draw.io AWS library (`mxgraph.aws4`, 2023+ icon set). No generic shapes, clipart, emoji or other icon packs.
- AWS services use the **resource icon**: `shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.<name>;` at **78 × 78**, `aspect=fixed`. Colored square tile, white glyph.
- External actors use the dark AWS general icons with no tile, fill `#232F3D`: `users`, `user`, `client` (laptop, 78 × 76).
- One icon per resource. The same service used twice gets two icons, told apart by a role in parentheses: "AWS WAF (auth)", "Amazon S3 (photos)".
- Never resize or recolor an icon outside its category color.
- An icon that renders as a blank square has a wrong `resIcon` name. Search the shape in draw.io and copy its style.

### Verified icon names

| Service | resIcon | Category |
| --- | --- | --- |
| AWS Lambda | `lambda` | Compute |
| Amazon EC2 | `ec2` | Compute |
| AWS Fargate / ECS / ECR | `fargate` / `ecs` / `ecr` | Containers |
| AWS App Runner | `app_runner` | Compute |
| Amazon S3 | `s3` | Storage |
| Amazon EFS / EBS | `elastic_file_system` / `elastic_block_store` | Storage |
| Amazon DynamoDB | `dynamodb` | Database |
| Amazon RDS / Aurora | `rds` / `aurora` | Database |
| Amazon ElastiCache | `elasticache` | Database |
| Amazon CloudFront | `cloudfront` | Networking |
| Amazon API Gateway | `api_gateway` | Networking |
| Elastic Load Balancing | `elastic_load_balancing` | Networking |
| Amazon Route 53 | `route_53` | Networking |
| AWS WAF / Shield | `waf` / `shield` | Security |
| Amazon Cognito | `cognito` | Security |
| AWS IAM | `identity_and_access_management` | Security |
| AWS KMS | `key_management_service` | Security |
| AWS Secrets Manager | `secrets_manager` | Security |
| AWS Certificate Manager | `certificate_manager_3` | Security |
| AWS Amplify / AppSync | `amplify` / `appsync` | Front-end web & mobile |
| Amazon EventBridge | `eventbridge` | App integration |
| Amazon SQS / SNS | `sqs` / `sns` | App integration |
| AWS Step Functions | `step_functions` | App integration |
| Amazon SES | `simple_email_service` | Business apps |
| Amazon CloudWatch | `cloudwatch_2` | Management |
| AWS CloudTrail | `cloudtrail` | Management |
| AWS Systems Manager | `systems_manager` | Management |
| AWS X-Ray | `xray` | Developer tools |
| AWS CodePipeline | `codepipeline` | Developer tools |
| Amazon Kinesis Data Streams | `kinesis_data_streams` | Analytics |
| Amazon Athena / AWS Glue | `athena` / `glue` | Analytics |
| Amazon Rekognition | `rekognition_2` | AI / ML |
| Amazon Bedrock | `bedrock` | AI / ML |
| Amazon SageMaker | `sagemaker` | AI / ML |

Names checked against draw.io's own AWS shape library (`Sidebar-AWS4.js`).

### Category colors (icon fill)

| Category | Fill |
| --- | --- |
| Compute, Containers | `#ED7100` |
| Storage, IoT | `#7AA116` |
| Database, Developer tools | `#C925D1` |
| Networking & Content Delivery, Analytics | `#8C4FFF` |
| Security / Identity / Compliance, Front-end web & mobile, Business apps | `#DD344C` |
| Application Integration, Management & Governance | `#E7157B` |
| AI / ML | `#01A88D` |

## 2. Groups

- Nesting order: **AWS Cloud** → **Region** → VPC → subnet. Draw VPC and subnets only when the design really has them. A serverless design gets no VPC box.
- AWS Cloud: `group_aws_cloud_alt`, solid line `#232F3E`. Header: `AWS Cloud — account 123456789012`.
- Region: `group_region`, dashed line `#00A4A6`, teal header text. Header: `Region ap-southeast-1 (Singapore)`.
- VPC: `group_vpc2`, line `#8C4FFF`. Public subnet: line `#7AA116`, fill `#F2F6E8`. Private subnet: line `#00A4A6`, fill `#E6F6F7`.
- Group headers: Helvetica 14, bold, top-left, `spacingLeft=30` so the text clears the group icon.
- **MUST** use a placeholder account ID (`123456789012`) in anything published. Never show a real account ID, ARN, domain or key.
- Actors (users, developer) sit **outside** the AWS Cloud box, on the left.
- Padding: 40 between a group border and the nearest icon or label. Each nested group is inset 40 on every side (50 on top, for the header).

## 3. Layout and spacing (moderate)

- Grid 10. Every coordinate is a multiple of 10.
- **Column pitch 240** (162 clear between 78-wide icons). **Row pitch 240** (enough for icon + 3-line label + a lane for lines).
- Every icon snaps to a column and a row. No free placement.
- Flow reads **left to right**.
- **Spine:** the main request path is one straight horizontal row. Example: Users → WAF → CloudFront → API Gateway → Lambda → S3.
- Row order, top to bottom: identity and auth above the spine; spine; async, events and AI below it; monitoring and alerts next; deploy and developer tooling at the bottom.
- A supporting resource sits next to the thing that uses it (web-bundle S3 straight under CloudFront).
- Size limit: about 7 columns × 4 rows, 16 icons. More than that, split it into two diagrams.
- Clearances: 30 between a line and any icon it does not connect to; 30 between parallel lines. Lines never run through an icon, and two lines never run on the same track end to end.

## 4. Labels

- Under the icon, centered, Helvetica 12, color `#232F3E`, white label background (lines passing under it do not strike through the text).
- Line 1: official service name, plus role in parentheses if needed: `Amazon S3 (photos)`.
- Lines 2–3: the key settings, separated by `·`: `Node.js 22 · arm64 · 512 MB`.
- At most 3 lines, about 30 characters per line. Break lines with `<br>`; never rely on auto-wrap.
- **MUST** be English. Use concrete numbers (`20 req/s`, `rate(15 minutes)`, `logs 7 days`).

## 5. Connectors

- Orthogonal routing, rounded corners, width 2, color `#545B64`, filled block arrowhead on the target end only.
- Line meaning:
  - **Solid gray** — synchronous request or data flow.
  - **Dashed gray** (`8 4`) — trigger, auth check, async call, schedule, deploy.
  - **Dashed green** `#7AA116` — client goes straight to storage (presigned URL).
- Every line gets a short label, lowercase verb phrase, 5 words max: `invoke`, `read / write`, `verify JWT`, `alarm`. Pass-through hops on the spine (WAF → CloudFront) may stay unlabeled.
- Line labels: Helvetica 11, white background, sitting on the line.
- Always set ports (`exitX/exitY`, `entryX/entryY`). Left-to-right links go right side → left side. Vertical links go bottom → top.
- Several lines on one icon side: spread them on 0.25 / 0.5 / 0.75.
- Long routes (a loop over the top of the diagram) use waypoints in empty lanes: between rows, or 70 below the Region header.
- At most 2 bends per line, 3 for a loop-around. Avoid crossings; if one is unavoidable, cross at 90°.

## 6. Look

- White background. No shadows, gradients, sketch mode or boxes behind icons.
- Allowed colors: the category fills, `#232F3E` (text, AWS Cloud), `#545B64` (lines), `#00A4A6` (Region), `#7AA116` (direct path). Nothing else.
- One font: Helvetica. Sizes: 14 bold group headers, 12 icon labels, 11 line labels.
- Export: PNG, zoom 200 %, white background, border 20.

## 7. XML rules

- Plain uncompressed `<mxfile><diagram><mxGraphModel>`. Root cells `id="0"` and `id="1" parent="0"`.
- Every cell uses `parent="1"` with absolute coordinates. Groups are visual frames only (`container=0`). This avoids relative-coordinate bugs.
- XML order is draw order: **groups first, then lines, then icons and actors last**, so labels sit on top of lines.
- IDs are short, unique kebab-case: `grp-region`, `lambda`, `s3-photos`, `e-invoke`.
- Every line has `source` and `target` set to icon IDs. No floating lines. Geometry: `<mxGeometry relative="1" as="geometry"/>`.
- `html=1` on every cell. Escape `&`, `<`, `>` and `"` inside `value` (`<br>` is written `&lt;br&gt;`).
- Before handing over: XML parses, IDs are unique, every source and target exists.

## 8. Style snippets

Service icon (swap `fillColor` and `resIcon`):

```
sketch=0;points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];outlineConnect=0;fontColor=#232F3E;fillColor=#ED7100;strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontFamily=Helvetica;fontSize=12;fontStyle=0;labelBackgroundColor=#FFFFFF;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.lambda;
```

Actor (swap `users` for `user` or `client`):

```
sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor=#232F3D;strokeColor=none;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontFamily=Helvetica;fontSize=12;fontStyle=0;labelBackgroundColor=#FFFFFF;aspect=fixed;pointerEvents=1;shape=mxgraph.aws4.users;
```

AWS Cloud group:

```
outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontFamily=Helvetica;fontSize=14;fontStyle=1;container=0;pointerEvents=0;collapsible=0;recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud_alt;verticalAlign=top;align=left;spacingLeft=30;fillColor=none;strokeColor=#232F3E;fontColor=#232F3E;dashed=0;
```

Region group: same as AWS Cloud, with `grIcon=mxgraph.aws4.group_region;strokeColor=#00A4A6;fontColor=#00A4A6;dashed=1;`

Solid line:

```
edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#545B64;strokeWidth=2;endArrow=block;endFill=1;endSize=6;fontFamily=Helvetica;fontSize=11;fontColor=#232F3E;labelBackgroundColor=#FFFFFF;
```

Dashed line: add `dashed=1;dashPattern=8 4;`. Direct-to-storage line: also set `strokeColor=#7AA116;`.

Port example (right side → left side): `exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;`

## 9. Checklist before posting

- [ ] Only `mxgraph.aws4` icons, each in its category color
- [ ] Spine is one straight horizontal row, flow left to right
- [ ] Every icon on the 240 grid
- [ ] Every line labeled (except spine pass-throughs) and its line type matches its meaning
- [ ] No line through an icon, no lines sharing a track
- [ ] Labels in English, 3 lines max
- [ ] Placeholder account ID, no real identifiers
- [ ] XML parses, IDs unique, every line has source and target
- [ ] Exported PNG at 200 %, white background

## 10. Reuse prompt

> Draw the architecture for \<service / use case> as draw.io XML. Follow the "AWS Architecture Diagram Standard (draw.io)" doc exactly: aws4 resource icons only, 240 grid, horizontal spine, labeled orthogonal connectors, groups → lines → icons in XML order.
