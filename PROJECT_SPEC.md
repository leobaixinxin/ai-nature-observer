# AI Nature Observer

## Codex 项目开发任务书 v1.0

**项目定位：** AI-powered Nature Observation Platform
**项目目标：** 构建一个利用多模态 AI 分析植物图像、管理观察事件、支持人工确认与纠错的 Web 应用。
**首要用途：** 全球 AI Application Engineer / AI Product Engineer / FDE 求职作品集。

---

# 1. 产品目标与设计原则

## 1.1 产品目标

建立一个能够***持续记录***、分析和理解自然对象变化的 AI 观察系统。

第一阶段以食虫植物作为观察对象，但系统架构必须支持未来扩展到其他植物、动物和自然现象。

用户能够：

1. 创建一个植物观察对象。
2. 上传植物图片。
3. 调用多模态模型分析图片。
4. 获得结构化观察结果。
5. 查看 AI 判断依据及不确定性。
6. 、修改或人工确认拒绝 AI 结果。
7. 保存完整观察历史。
8. 对比不同时期的观察结果。
9. 通过数据评估 AI 分析质量。

## 1.2 核心产品原则

### 原则 A：模型输出不等于事实

所有 AI 输出必须标记为模型推断，不得直接视为真实观察事实。

### 原则 B：观察事实与模型推断分离

例如：

- 观察事实：图片中存在绿色叶片。
- 模型推断：叶片可能属于捕蝇草。
- 人工确认：用户确认该植物是捕蝇草。

三者必须独立存储。

### 原则 C：人工纠错必须可追踪

用户修改模型结果时，不得覆盖原始模型输出。

必须保留：

- 原始模型输出。
- 人工修改内容。
- 修改时间。
- 修改原因。
- 对应的模型版本。

### 原则 D：先建立可靠工作流，再增加 Agent

MVP 采用确定性工作流。

模型不能自主删除记录、修改用户确认结果或执行未经授权的操作。

### 原则 E：所有模型能力必须可以评估

每次模型调用应记录模型标识、Prompt 版本、耗时、Token 用量（若提供）、错误信息和结果。

---

# 2. 技术架构

## 2.1 技术栈

### Frontend

- Next.js（App Router）
- React
- TypeScript
- Tailwind CSS
- shadcn/ui
- TanStack Query
- Zod

### Backend

- Python 3.12+
- FastAPI
- Pydantic
- SQLAlchemy 2.x
- Alembic

### AI

- OpenAI 多模态 API
- Structured Outputs / JSON Schema
- 独立的 AI Provider Adapter

### Database

- PostgreSQL
- SQLAlchemy ORM

### Image Processing

- Pillow
- OpenCV（第二阶段）

### Infrastructure

- Docker
- Docker Compose
- pytest
- Vitest
- Playwright
- GitHub Actions

## 2.2 系统架构

```text
                 User
                  |
                  v
        Next.js Web Application
                  |
             REST API
                  |
                  v
             FastAPI
                  |
       +----------+----------+
       |          |          |
       v          v          v
    Plants    Observations   AI Service
       |          |          |
       +----------+----------+
                  |
                  v
              PostgreSQL
                  |
                  v
             File Storage

AI Service
    |
    +---- Model Provider Adapter
    |
    +---- Prompt Manager
    |
    +---- Output Validator
    |
    +---- Evaluation Logger
```

## 2.3 架构要求

1. 前端不得直接调用模型 API。
2. API Key 只能存放在后端环境变量中。
3. AI Provider 必须通过统一接口调用。
4. 数据库访问必须经过 Repository / Service 层。
5. 模型输出必须通过 Pydantic 校验。
6. 图片文件和数据库元数据分开管理。
7. 所有关键操作必须有明确错误处理。
8. AI 分析过程必须可追踪。

---

# 3. 项目目录结构

```text
ai-nature-observer/
│
├── AGENTS.md
├── PROJECT_SPEC.md
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
│
├── apps/
│   └── web/
│       ├── AGENTS.md
│       ├── app/
│       │   ├── page.tsx
│       │   ├── layout.tsx
│       │   ├── plants/
│       │   │   ├── page.tsx
│       │   │   └── [id]/
│       │   │       └── page.tsx
│       │   ├── observations/
│       │   │   ├── page.tsx
│       │   │   └── [id]/
│       │   │       └── page.tsx
│       │   └── settings/
│       │       └── page.tsx
│       │
│       ├── components/
│       │   ├── plants/
│       │   ├── observations/
│       │   ├── analysis/
│       │   ├── feedback/
│       │   └── ui/
│       │
│       ├── hooks/
│       ├── lib/
│       │   ├── api-client.ts
│       │   ├── schemas.ts
│       │   └── utils.ts
│       │
│       └── tests/
│
├── services/
│   └── api/
│       ├── AGENTS.md
│       ├── app/
│       │   ├── main.py
│       │   ├── core/
│       │   ├── api/
│       │   │   └── v1/
│       │   ├── models/
│       │   ├── schemas/
│       │   ├── repositories/
│       │   ├── services/
│       │   ├── ai/
│       │   │   ├── providers/
│       │   │   ├── prompts/
│       │   │   ├── schemas/
│       │   │   └── evaluators/
│       │   └── storage/
│       │
│       ├── alembic/
│       ├── tests/
│       └── pyproject.toml
│
├── packages/
│   └── contracts/
│       └── observation.schema.json
│
├── evaluation/
│   ├── datasets/
│   ├── test_cases/
│   ├── scripts/
│   └── reports/
│
├── docs/
│   ├── architecture.md
│   ├── data-model.md
│   ├── api-spec.md
│   ├── ai-design.md
│   ├── failure-cases.md
│   └── product-decisions.md
│
└── infrastructure/
    ├── docker/
    └── scripts/
```

目录可以随着开发调整，但必须保持前后端、AI 服务、数据模型和测试职责清晰。

---

# 4. AGENTS.md 项目开发规范

以下内容作为仓库根目录的 AGENTS.md。

```markdown
# AI Nature Observer - Agent Instructions

## 1. Project Context

Build an AI-powered nature observation platform.

Primary goal:
Create a production-minded AI application that demonstrates:
- LLM integration
- Multimodal image analysis
- Structured outputs
- Human-in-the-loop workflows
- Model evaluation
- Reliable backend engineering

MVP focuses on plant image observation.

## 2. Architecture Rules

- Frontend: Next.js + TypeScript.
- Backend: Python + FastAPI.
- Database: PostgreSQL.
- ORM: SQLAlchemy 2.x.
- Migrations: Alembic.
- AI: Provider abstraction.
- API: REST with version prefix /api/v1.

Frontend must never call the LLM provider directly.

All model API keys must remain on the server.

## 3. Engineering Rules

- Prefer simple and maintainable implementations.
- Avoid unnecessary abstractions.
- Use strict TypeScript.
- Use Pydantic for backend validation.
- Use Zod for frontend validation.
- Keep business logic out of API route handlers.
- Use database migrations for schema changes.
- Use dependency injection for external services.
- Do not silently swallow exceptions.
- Never commit secrets.

## 4. AI Rules

- Model outputs are hypotheses, not ground truth.
- Never treat model confidence as calibrated probability.
- Preserve original model outputs.
- Preserve user corrections independently.
- Validate every structured output.
- Record model and prompt versions.
- Provide explicit failure states.
- Do not fabricate observations.
- Distinguish observed facts from inferred conclusions.

## 5. Testing Rules

Every feature must include relevant tests.

Backend:
- pytest
- API integration tests
- Service unit tests

Frontend:
- Vitest
- Component tests

End-to-end:
- Playwright

AI:
- Schema validation tests
- Mock provider tests
- Evaluation dataset tests

Tests must not require paid model API calls by default.

## 6. Documentation Rules

Update relevant documentation when changing:
- Architecture
- Database schema
- API contracts
- AI prompts
- Model evaluation
- Product behavior

Document important design decisions in docs/product-decisions.md.

Document known model failures in docs/failure-cases.md.

## 7. Development Workflow

Before implementing:
1. Read this file.
2. Read PROJECT_SPEC.md.
3. Inspect the existing code.
4. Identify impacted modules.
5. Write an implementation plan for complex changes.

After implementing:
1. Run relevant tests.
2. Run type checks.
3. Run lint.
4. Check database migrations.
5. Update documentation.
6. Report completed work and known limitations.

Never claim a test passed unless it was actually executed.
```

子目录 `apps/web/AGENTS.md` 应补充前端组件、数据获取、状态管理和无障碍规范。

子目录 `services/api/AGENTS.md` 应补充 Python 类型标注、事务管理、异步任务和 API 分层规范。

---

# 5. 数据模型设计

第一版围绕五个核心实体设计。

## 5.1 Plant

植物观察对象。

| 字段          | 类型             | 说明    |
| ----------- | -------------- | ----- |
| id          | UUID           | 主键    |
| name        | VARCHAR        | 名称    |
| species     | VARCHAR NULL   | 已确认物种 |
| description | TEXT NULL      | 描述    |
| created_at  | TIMESTAMP      | 创建时间  |
| updated_at  | TIMESTAMP      | 更新时间  |
| archived_at | TIMESTAMP NULL | 归档时间  |

注意：species 应表示已确认的物种，不得直接使用未确认的 AI 推断覆盖它。

## 5.2 Observation

一次观察行为。

| 字段          | 类型        | 说明                       |
| ----------- | --------- | ------------------------ |
| id          | UUID      | 主键                       |
| plant_id    | UUID      | 所属植物                     |
| observed_at | TIMESTAMP | 实际观察时间                   |
| source      | VARCHAR   | manual / camera / import |
| note        | TEXT NULL | 用户备注                     |
| created_at  | TIMESTAMP | 创建时间                     |

## 5.3 MediaAsset

图片资源。

| 字段             | 类型        | 说明      |
| -------------- | --------- | ------- |
| id             | UUID      | 主键      |
| observation_id | UUID      | 所属观察    |
| storage_key    | VARCHAR   | 存储路径    |
| mime_type      | VARCHAR   | MIME 类型 |
| file_size      | BIGINT    | 文件大小    |
| width          | INTEGER   | 图片宽度    |
| height         | INTEGER   | 图片高度    |
| checksum       | VARCHAR   | 文件校验值   |
| created_at     | TIMESTAMP | 上传时间    |

## 5.4 AIAnalysis

模型分析记录。

| 字段             | 类型           | 说明        |
| -------------- | ------------ | --------- |
| id             | UUID         | 主键        |
| observation_id | UUID         | 所属观察      |
| provider       | VARCHAR      | 模型提供商     |
| model_name     | VARCHAR      | 模型名称      |
| prompt_version | VARCHAR      | Prompt 版本 |
| status         | VARCHAR      | 分析状态      |
| result_json    | JSONB        | 结构化模型结果   |
| raw_response   | JSONB NULL   | 原始响应（需脱敏） |
| latency_ms     | INTEGER NULL | 响应耗时      |
| input_tokens   | INTEGER NULL | 输入 Token  |
| output_tokens  | INTEGER NULL | 输出 Token  |
| error_code     | VARCHAR NULL | 错误类型      |
| created_at     | TIMESTAMP    | 创建时间      |

## 5.5 HumanReview

人工审核记录。

| 字段               | 类型         | 说明                                                     |
| ---------------- | ---------- | ------------------------------------------------------ |
| id               | UUID       | 主键                                                     |
| analysis_id      | UUID       | 对应分析                                                   |
| status           | VARCHAR    | confirmed / corrected / rejected / unable_to_determine |
| corrected_result | JSONB NULL | 修正结果                                                   |
| reason           | TEXT NULL  | 修改原因                                                   |
| created_at       | TIMESTAMP  | 操作时间                                                   |

人工审核采用追加式记录，不允许直接覆盖模型结果。

## 5.6 实体关系

```text
Plant
  |
  | 1:N
  v
Observation
  |
  | 1:N
  v
MediaAsset

Observation
  |
  | 1:N
  v
AIAnalysis
  |
  | 1:N
  v
HumanReview
```

一个 Observation 可以有多张图片，也可以有多次 AI 分析和人工审核。

数据库必须建立必要的外键、索引和级联删除策略。

默认采用软删除或归档机制，不能随意级联删除观察历史。

---

# 6. AI 输出结构设计

所有分析结果必须遵循统一 Schema。

建议定义：

```json
{
  "summary": "观察到一片呈扇形的绿色叶片",
  "observed_features": [
    {
      "feature": "leaf_shape",
      "value": "fan-shaped",
      "evidence": "图像中可见扇形轮廓"
    }
  ],
  "hypotheses": [
    {
      "label": "Ginkgo biloba",
      "reason": "叶片具有扇形轮廓和放射状叶脉",
      "confidence_score": 0.7
    }
  ],
  "uncertainties": [
    "缺少叶片背面图片"
  ],
  "suggested_actions": [
    "补充叶片背面照片"
  ],
  "needs_human_review": true
}
```

重要要求：

1. confidence_score 只是模型提供的评分，不是经过校准的概率。
2. observed_features 必须与 hypotheses 分开。
3. 不允许没有证据的确定性描述。
4. 模型无法判断时必须允许返回空候选结果。
5. 需要人工确认的内容必须显式标记。
6. 模型输出必须经过服务端 Schema 校验。
7. 原始输出必须保留，不能只保存前端展示后的文本。

---

# 7. API 设计

统一前缀：

`/api/v1`

## 7.1 植物管理

| Method | Endpoint             | 功能     |
| ------ | -------------------- | ------ |
| POST   | /plants              | 创建植物   |
| GET    | /plants              | 获取植物列表 |
| GET    | /plants/{id}         | 获取植物详情 |
| PATCH  | /plants/{id}         | 修改植物   |
| POST   | /plants/{id}/archive | 归档植物   |

## 7.2 观察管理

| Method | Endpoint           | 功能     |
| ------ | ------------------ | ------ |
| POST   | /observations      | 创建观察   |
| GET    | /observations      | 获取观察列表 |
| GET    | /observations/{id} | 获取观察详情 |
| PATCH  | /observations/{id} | 修改观察备注 |

## 7.3 图片管理

| Method | Endpoint                 | 功能     |
| ------ | ------------------------ | ------ |
| POST   | /observations/{id}/media | 上传图片   |
| GET    | /media/{id}              | 获取图片信息 |
| DELETE | /media/{id}              | 删除图片   |

图片上传要求：

- 限制允许的 MIME 类型。
- 限制文件大小。
- 校验实际图片内容，不能只信任文件扩展名。
- 生成安全的文件名。
- 不允许任意路径写入。
- MVP 限制单张图片大小，例如 10MB。
- 不允许未经授权访问其他用户的图片。

## 7.4 AI 分析

| Method | Endpoint                    | 功能     |
| ------ | --------------------------- | ------ |
| POST   | /observations/{id}/analyze  | 发起分析   |
| GET    | /analyses/{id}              | 获取分析结果 |
| GET    | /observations/{id}/analyses | 获取历史分析 |

分析状态：

- pending
- processing
- succeeded
- failed

需要支持请求超时、重试和重复请求保护。

如果第一版采用同步分析，也必须保留状态模型，避免后续升级异步任务时大幅修改数据结构。

## 7.5 人工审核

| Method | Endpoint               | 功能     |
| ------ | ---------------------- | ------ |
| POST   | /analyses/{id}/reviews | 提交审核   |
| GET    | /analyses/{id}/reviews | 获取审核历史 |

审核请求示例：

```json
{
  "status": "corrected",
  "corrected_result": {
    "summary": "识别结果不准确",
    "species": "unknown"
  },
  "reason": "缺少足够的物种识别证据"
}
```

## 7.6 系统接口

| Method | Endpoint | 功能     |
| ------ | -------- | ------ |
| GET    | /health  | 健康检查   |
| GET    | /ready   | 服务就绪检查 |
| GET    | /metrics | 基础运行指标 |

生产环境中的 metrics 接口必须限制访问权限。

所有接口统一使用 JSON 响应，并定义一致的错误格式。

---

# 8. 前端页面设计

## 8.1 Dashboard

展示：

- 植物总数。
- 观察记录数量。
- 最近观察事件。
- 待人工确认数量。
- 最近模型分析状态。

## 8.2 Plants

植物管理页面：

- 植物列表。
- 新建植物。
- 植物详情。
- 最近观察记录。
- 归档。

## 8.3 Observation Detail

观察详情页面：

- 原始图片。
- 观察时间。
- 用户备注。
- AI 分析结果。
- 分析依据。
- 不确定性。
- 历史分析记录。
- 人工审核记录。

## 8.4 AI Review

重点页面。

需要清晰区分：

- AI 推断。
- 原始证据。
- 用户确认结果。

交互包括：

- 确认 AI 结果。
- 修改 AI 结果。
- 拒绝 AI 结果。
- 无法判断。
- 重新分析。

提交修改时必须保留历史版本。

## 8.5 History

按照时间排序展示观察记录。

后续增加：

- 图片对比。
- 状态变化。
- AI 周报。

---

# 9. 分阶段 Codex 开发任务

开发必须严格按照阶段推进。

不要让 Codex 一次性生成整个项目。

每个阶段完成后，先检查代码、运行测试、修复问题，再进入下一阶段。

## Phase 0：工程初始化

任务：

1. 创建项目仓库。
2. 创建 Next.js 应用。
3. 创建 FastAPI 应用。
4. 建立 Docker Compose。
5. 配置 PostgreSQL。
6. 配置环境变量。
7. 编写 AGENTS.md。
8. 建立 README。
9. 配置 GitHub Actions。

验收：

- 前端可以启动。
- 后端可以启动。
- PostgreSQL 可以连接。
- Docker Compose 可以运行。
- /health 返回正常。
- 前后端基础测试通过。
- 敏感配置不进入 Git。

## Phase 1：基础数据系统

任务：

1. 创建 Plant 模型。
2. 创建 Observation 模型。
3. 创建 MediaAsset 模型。
4. 创建 AIAnalysis 模型。
5. 创建 HumanReview 模型。
6. 编写 Alembic Migration。
7. 实现 Repository。
8. 实现 CRUD API。
9. 实现前端植物管理页面。
10. 实现观察记录页面。

验收：

- 可以创建植物。
- 可以创建观察记录。
- 可以查询植物及其观察历史。
- 可以编辑备注。
- 可以归档植物。
- 数据库迁移可以重复部署。
- API 集成测试通过。

## Phase 2：图片上传系统

任务：

1. 实现图片上传 API。
2. 实现图片格式验证。
3. 实现图片大小验证。
4. 实现图片存储服务。
5. 保存图片元数据。
6. 实现图片预览。
7. 实现观察详情页面。

验收：

- 支持 JPEG、PNG、WebP。
- 拒绝不支持的文件格式。
- 拒绝超过限制的文件。
- 图片可以正常预览。
- 数据库可以查询图片元数据。
- 删除图片不会产生孤立记录。
- 文件访问经过权限校验。

## Phase 3：LLM 多模态分析

任务：

1. 创建统一 AI Provider 接口。
2. 实现 OpenAI Provider。
3. 建立 Prompt 模板。
4. 定义 Pydantic 输出 Schema。
5. 实现图片分析服务。
6. 实现模型结果验证。
7. 保存 AIAnalysis。
8. 记录模型调用日志。
9. 实现分析状态页面。
10. 编写 Mock Provider。

验收：

- 能够对上传图片执行 AI 分析。
- 模型输出符合 Schema。
- 不合法输出不会直接保存为成功结果。
- 模型调用失败有明确错误状态。
- API Key 不暴露给前端。
- 可以切换 Mock Provider。
- 可以记录模型名称、Prompt 版本和耗时。
- 自动化测试不依赖真实付费 API。

## Phase 4：不确定性与人工确认

任务：

1. 定义 AI 假设与观察事实的数据边界。
2. 实现不确定性展示。
3. 实现候选结果。
4. 实现确认操作。
5. 实现修改操作。
6. 实现拒绝操作。
7. 实现无法判断状态。
8. 保存完整审核历史。
9. 实现审核前后结果对比。
10. 建立纠错统计。

验收：

- AI 原始结果不可被人工操作覆盖。
- 用户修改后产生新的审核记录。
- 不同审核状态有清晰的 UI 表现。
- 纠错原因可以保存。
- 历史结果可以追溯。
- 用户不能直接修改其他用户的记录。

## Phase 5：Evaluation 模型评估

任务：

1. 建立人工标注数据集。
2. 定义测试样本结构。
3. 建立模型输出评估脚本。
4. 计算结构化输出通过率。
5. 计算识别准确率。
6. 统计人工纠错率。
7. 记录响应时间。
8. 记录 Token 和成本。
9. 生成评估报告。
10. 建立模型失败案例库。

验收：

- 能够使用固定数据集重复测试。
- 不同 Prompt 版本可以比较。
- 不同模型可以比较。
- 能够发现输出格式错误。
- 能够分析错误类别。
- 评估结果可以导出。
- 不能将模型自评的 confidence 当作真实准确率。

## Phase 6：历史观察与趋势分析

任务：

1. 建立时间线。
2. 实现图片对比。
3. 实现历史分析查询。
4. 实现观察摘要。
5. 实现时间区间筛选。
6. 展示观察记录变化。

验收：

- 用户可以按照时间查看历史。
- 可以比较不同时间的图片。
- 历史分析与原始图片正确关联。
- AI 摘要引用实际观察记录。
- 无足够数据时明确提示，不得编造趋势。

## Phase 7：部署与作品集完善

任务：

1. 完善 Docker 部署。
2. 配置生产环境变量。
3. 配置数据库备份。
4. 增加日志。
5. 增加基础监控。
6. 增加异常处理。
7. 编写部署文档。
8. 完成 README。
9. 制作项目演示视频。
10. 完成架构和评估报告。

验收：

- 可以在干净环境中部署。
- 不依赖开发机本地数据。
- 服务重启后数据仍然存在。
- API Key 不暴露。
- 关键接口有测试。
- README 能指导第三方完成安装。
- 演示视频展示完整观察闭环。

---

# 10. 测试与质量标准

## 10.1 后端

- pytest
- API integration tests
- Schema validation tests
- Database transaction tests
- AI Provider mock tests

## 10.2 前端

- Vitest
- Component tests
- Zod validation tests
- Playwright E2E tests

## 10.3 AI

建立至少 50 个初始人工标注测试样本。

样本应覆盖：

- 正常植物图片。
- 不同角度。
- 光线不足。
- 模糊图片。
- 遮挡图片。
- 非植物图片。
- 无法判断的图片。
- 相似物种图片。

建议追踪：

| 指标                      | 说明        |
| ----------------------- | --------- |
| Schema Pass Rate        | 结构化输出通过率  |
| Classification Accuracy | 分类准确率     |
| Human Correction Rate   | 人工纠错率     |
| Abstention Quality      | 应拒绝判断时的表现 |
| Latency                 | 模型响应时间    |
| Cost per Analysis       | 单次分析成本    |

不要预先假定模型能够达到某个准确率。先建立基线，再通过实验优化。

---

# 11. 安全和可靠性要求

1. 不允许 API Key 出现在前端代码。
2. 图片上传必须验证文件内容。
3. 防止任意文件路径写入。
4. 对用户数据实施访问隔离。
5. 对 AI 输入进行长度和资源限制。
6. 模型输出必须进行 Schema 校验。
7. 模型错误不能破坏已有观察记录。
8. 重要操作需要事务保护。
9. 记录关键异常和调用耗时。
10. 删除和归档操作必须有明确策略。
11. 记录 Prompt Injection 等潜在输入攻击案例。
12. AI 分析不能执行未经授权的系统操作。

MVP 可以暂不实现完整用户注册系统，但在数据库和服务层必须预留 user_id 和数据隔离设计。公开部署前必须完成认证、授权、限流和数据隔离。

---

# 12. Git 提交规范

建议使用 Conventional Commits：

- feat: 新功能
- fix: 修复问题
- refactor: 重构
- test: 测试
- docs: 文档
- chore: 工程维护

每个 Phase 完成后建立 Git Tag。

例如：

- v0.1.0-foundation
- v0.2.0-observation
- v0.3.0-multimodal-ai
- v0.4.0-human-review
- v0.5.0-evaluation
- v1.0.0-mvp

---

# 13. 最终作品集交付标准

项目完成后，必须具备以下成果：

## 软件成果

- 可运行的 Web 产品。
- 完整前后端代码。
- Docker 部署。
- 数据库迁移。
- 自动化测试。

## AI 工程成果

- 多模态模型集成。
- 结构化输出。
- Prompt 版本管理。
- 人工确认机制。
- 模型评估数据集。
- 模型失败案例报告。

## 产品设计成果

- 产品需求文档。
- 系统架构图。
- AI 交互设计。
- 人机协作流程。
- 关键产品决策记录。

## 求职展示成果

- GitHub 仓库。
- 英文 README。
- 英文架构文档。
- 英文项目介绍。
- 3～5 分钟产品演示视频。
- AI Evaluation 报告。

---

# 14. Codex 执行规则

Codex 必须遵循以下工作方式：

1. 每次只执行一个明确的开发阶段。
2. 开始之前先检查仓库现状。
3. 先制定计划，再修改代码。
4. 不允许为了快速完成而跳过测试。
5. 不允许擅自删除已有功能。
6. 不允许擅自更换核心技术栈。
7. 不允许在没有解释的情况下引入大型依赖。
8. 不允许使用真实 API 调用作为所有测试的前提。
9. 每个功能必须具备验收标准。
10. 完成后汇报修改文件、测试结果、已知问题和下一步建议。

如果发现任务书存在技术冲突，应先提出问题，不得自行改变核心产品目标。

**项目最终原则：**

Build a reliable AI observation system, not just an AI demo.

让 AI 能够观察、推断、解释、接受纠错，并通过真实数据持续改进。
