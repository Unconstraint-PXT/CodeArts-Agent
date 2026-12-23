# 高校AI学术事务轻量化助手 技术设计文档

---

# 一、需求与存量功能关系分析

## 1.1 需求功能与存量功能对比

本项目为**全新建设项目**。经对工作目录 `E:\CodeArts Agent\ai-college-academic-assistant` 进行全量代码扫描（Glob 搜索 `**/*.py`、`**/*.vue`、`**/*.ts`、`**/*.js` 均无结果），确认当前不存在任何存量源代码、存量接口或存量数据模型。因此 spec.md 中定义的全部 10 项核心能力均属于"需要新增的功能"，无已实现功能可复用、无存量功能需扩展。

### 1.1.1 已实现功能

| 需求功能 | 存量功能 | 代码位置 | 匹配度 |
|---------|---------|---------|--------|
| （无） | 项目为新建，无存量代码 | — | 0% |

### 1.1.2 需要扩展的功能

| 需求功能 | 存量功能 | 差异说明 | 扩展方向 |
|---------|---------|---------|---------|
| （无） | 无存量代码 | — | 全部新建 |

### 1.1.3 需要新增的功能或接口

按业务模块分组，列出 spec.md 第 5 章全部核心能力对应的新建功能点。每个功能点标注输入、输出、核心逻辑及模块依赖。

**① 认证授权模块（auth）**
- 用户登录认证：输入（学号/工号 + 密码），输出（JWT 令牌 + 角色信息），核心逻辑（身份校验后签发 JWT，角色区分学生/教师/管理员）。依赖：用户模块。
- 角色权限校验：输入（请求 + JWT），输出（放行/拒绝），核心逻辑（解析令牌角色，比对接口所需权限）。依赖：全部业务模块。

**② 证书材料模块（certificate）**
- 证书文件上传：输入（文件流 + 当前学生），输出（材料ID），核心逻辑（格式白名单校验→大小校验→哈希去重→本地存储→绑定学生→落库）。依赖：文件存储、用户模块。
- 本地模拟OCR识别：输入（材料ID），输出（证书名称/机构/日期/编号 + 各字段置信度），核心逻辑（本地规则引擎按文件名与内容特征模拟提取，禁止外部网络调用）。依赖：无外部依赖。
- 识别结果核对修改：输入（材料ID + 修正字段），输出（更新后材料），核心逻辑（学生覆写识别字段并保存）。依赖：证书材料模块。

**③ 加分规则模块（rule）**
- 规则配置管理：输入（规则数据），输出（规则记录），核心逻辑（管理员增删改查加分规则，同步刷新Redis缓存标志）。依赖：Redis。
- 缓存优先读取：输入（证书名称 + 机构），输出（匹配规则列表），核心逻辑（先查Redis，未命中回源OpenGauss并回写缓存；Redis不可用时降级直查数据库）。依赖：Redis、OpenGauss。
- 规则匹配引擎：输入（证书信息），输出（匹配规则 + 加分项），核心逻辑（按适用证书名称关键词模糊匹配 + 机构匹配）。依赖：缓存优先读取。

**④ 加分核算模块（score）**
- 单证书加分计算：输入（证书 + 匹配规则），输出（加分明细 + 分值），核心逻辑（按规则分值累加，支持单证书多加分项）。依赖：加分规则模块。
- 类别上限封顶：输入（学生 + 类别 + 该类加分合计），输出（封顶后分值），核心逻辑（超过类别上限按上限计入）。依赖：加分规则模块。
- 核算明细生成：输入（学生证书集合），输出（逐证书明细 + 合计），核心逻辑（汇总各证书加分并执行封顶）。依赖：加分核算、证书材料模块。

**⑤ 申报模块（declaration）**
- 申报表自动生成：输入（学生学号），输出（申报表预览），核心逻辑（查询学生已核算证书，组装学生信息+证书明细+加分明细+合计）。依赖：证书材料、加分核算、用户模块。
- 申报表提交/撤回：输入（申报ID + 操作），输出（申报状态），核心逻辑（提交→状态置"待审核"并通知教师；撤回→状态置"草稿"）。依赖：审核模块（通知）。
- 申报查询：输入（学生学号/教师班级），输出（申报列表/详情），核心逻辑（按归属与权限过滤查询）。依赖：用户模块。

**⑥ 审核模块（audit）**
- 教师在线审核：输入（申报ID + 通过/驳回 + 意见），输出（审核结果），核心逻辑（权限校验→状态校验→更新状态→保存审核记录→通知学生）。依赖：申报模块、用户模块。
- 批量审核：输入（申报ID列表 + 通过），输出（批量结果），核心逻辑（逐份校验权限后批量置"已通过"；批量驳回不支持，需逐份填写意见）。依赖：审核模块。
- 审核记录留存：输入（审核操作），输出（不可篡改记录），核心逻辑（记录操作人/时间/结果/意见）。依赖：审计日志。

**⑦ AI预审模块（precheck，本地模拟）**
- 批量预审触发：输入（申报ID列表，≤50），输出（预审报告），核心逻辑（逐份执行5项检查并分级汇总，禁止自动改变申报状态）。依赖：重复合规识别、加分规则模块。
- 5项检查：完整性/有效期/匹配性/重复性/合规性，各项独立判定并产出问题描述与建议。
- 预审结果分级：通过（全项通过）/警告（非致命问题）/不通过（致命问题如重复证书）。

**⑧ 重复与合规识别模块（compliance）**
- 证书编号重复检测：输入（证书编号），输出（重复标记），核心逻辑（编号标准化后全局比对，首次有效、后续标记"重复-无效"）。依赖：证书材料模块。
- 证书信息重复检测：输入（名称+机构+日期），输出（疑似重复标记），核心逻辑（无编号时按三字段完全一致判定疑似重复）。依赖：证书材料模块。
- 不合规材料识别：输入（证书材料），输出（不合规类型），核心逻辑（过期/模糊/缺信息/类型不符判定）。依赖：加分规则模块（有效期）。
- 合规性报告生成：输入（批次材料），输出（重复清单+不合规清单），核心逻辑（汇总检测结果）。依赖：重复合规识别。

**⑨ 排名模块（ranking）**
- 多维度排名：输入（范围=班级/专业/年级 + 范围标识），输出（学生总分+名次列表），核心逻辑（仅汇总"已通过"加分→按总分降序→并列同名次处理）。依赖：加分核算、用户模块。
- 排名实时刷新：输入（范围），输出（最新排名），核心逻辑（重新计算并保存排名记录）。依赖：排名模块。

**⑩ 报表导出模块（report）**
- Excel报表生成：输入（导出范围），输出（.xlsx文件流），核心逻辑（查询已通过加分数据→组装表头加粗+按排名升序→命名"综测排名_范围_YYYYMMDD.xlsx"）。依赖：排名模块、openpyxl。
- 报表范围选择：输入（单班/多班/全专业），输出（分区Excel），核心逻辑（按班级分区输出）。依赖：排名模块。

**⑪ 公共基础模块（common）**
- 结构化日志、统一异常与错误码、配置外部化、审计日志、敏感信息脱敏、文件存储管理、监控指标暴露。

## 1.2 存量功能详细分析

本项目为新建项目，无存量代码可供逐项分析。以下对项目**技术基座约定**与**落地约束条件**进行说明，作为增量设计的约束输入。

**技术基座约定**（来源：项目背景 + spec.md 第3章）：

| 维度 | 选型 | 约束说明 |
|------|------|---------|
| 后端框架 | Python 3.10+ / FastAPI | 异步框架，适合并发上传场景 |
| 前端框架 | Vue 3 + Vite（轻量化） | 双角色单页应用，学生端/教师端按路由隔离 |
| 数据库 | OpenGauss | 启用 TDE 透明数据加密，应用层无感知加解密 |
| 缓存 | Redis | 加分规则缓存优先读取，降级直查数据库 |
| AI能力 | 本地模拟 | 禁止调用外部 MaaS 接口、不配置 API 密钥、不发起外部网络请求 |
| 文件存储 | 本地文件系统 | 存储证书原始文件，非对象存储 |

**落地约束条件**：
1. **AI本地化约束**：OCR 识别与 AI 预审均为本地规则引擎模拟实现，不依赖任何外部网络接口（spec.md 5.2.1规则5、5.6.1规则5）。
2. **数据加密约束**：OpenGauss TDE 对全部业务数据透明加密，应用层通过标准 SQL 访问，无需额外加解密代码（spec.md 4.3规则3）。
3. **缓存一致性约束**：加分规则变更时需同步刷新 Redis 缓存与缓存标志位（spec.md 6.4字段10）。
4. **权限隔离约束**：学生端与教师端功能严格隔离，教师仅可审核负责班级（spec.md 4.3规则2、5.10.1规则4）。
5. **状态流转约束**：申报状态机为 草稿→待审核→已通过/已驳回，已提交不可直接修改需先撤回（spec.md 5.4.1规则4/5）。
6. **审计不可篡改约束**：审核记录与审计日志一经写入不可修改（spec.md 5.10.1规则5、4.3规则7）。
7. **仅Web约束**：仅提供 Web 网页应用，不涉及移动端 App（spec.md 1.4职责边界6）。

---

# 二、增量设计方案

## 2.1 实现模型

### 2.1.1 上下文视图

本视图展示系统与外部角色及基础设施的交互关系。前端为轻量化 Vue 单页应用，通过 HTTPS 调用后端 RESTful API；后端 FastAPI 作为唯一业务入口，向下访问 OpenGauss、Redis 与本地文件存储。所有 AI 逻辑封装在后端进程内，无外部 AI 服务调用。

```plantuml
@startuml
left to right direction
skinparam rectangle {
    BackgroundColor<<system>> #LightBlue
    BackgroundColor<<person>> #LightGreen
    BackgroundColor<<storage>> #LightYellow
    BackgroundColor<<infra>> #LightGray
}

actor "学生" as Student <<person>>
actor "教师" as Teacher <<person>>
actor "系统管理员" as Admin <<person>>

rectangle "高校AI学术事务轻量化助手" as System <<system>> {
    rectangle "前端\n(Vue3 + Vite)" as FE
    rectangle "后端\n(FastAPI)" as BE {
        rectangle "本地OCR引擎" as OCR
        rectangle "本地AI预审引擎" as AIEngine
    }
}

database "OpenGauss\n(TDE透明加密)" as DB <<storage>>
database "Redis" as Cache <<storage>>
storage "本地文件存储" as FileStore <<storage>>

Student --> FE : HTTPS / 学生端页面
Teacher --> FE : HTTPS / 教师端页面
Admin --> FE : HTTPS / 管理端页面
FE --> BE : RESTful API (JSON)

BE --> DB : SQL (业务数据读写)
BE --> Cache : 读写加分规则缓存
BE --> FileStore : 存取证书原始文件
BE ..> OCR : 进程内调用
BE ..> AIEngine : 进程内调用

note right of OCR : 纯本地实现\n禁止外部网络请求
note right of AIEngine : 纯本地规则引擎\n禁止外部网络请求

@enduml
```

**通信协议与调用频率说明**：
- 学生/教师 ↔ 前端：HTTPS，会话级，学生上传为高频操作（支持50并发）。
- 前端 ↔ 后端：HTTPS + JSON，RESTful，上传为 multipart/form-data。
- 后端 ↔ OpenGauss：TCP + SQL，连接池复用，申报提交/审核为事务操作。
- 后端 ↔ Redis：TCP，连接池复用，加分核算时高频读取规则缓存。
- 后端 ↔ 文件存储：本地 IO，上传时写入、OCR与预审时读取。

### 2.1.2 服务/组件总体架构

后端采用**分层架构 + 按业务领域分模块**的组织方式。自上而下分为：路由层（Router）→ 服务层（Service）→ 数据访问层（Repository）→ 数据模型层（Model）。公共能力（认证、日志、异常、配置、审计、文件存储）横切各模块。

```plantuml
@startuml
skinparam componentStyle rectangle
skinparam package {
    BackgroundColor #FAFAFA
}

package "前端 (Vue3)" as FE {
    component "学生端视图" as StudentView
    component "教师端视图" as TeacherView
    component "管理端视图" as AdminView
    component "公共组件库" as FECommon
    component "HTTP客户端(Axios)" as HttpClient
    component "状态管理(Pinia)" as Store
}

package "后端 (FastAPI)" as BE {

    package "路由层 (Router)" {
        component "认证路由" as AuthRouter
        component "证书路由" as CertRouter
        component "申报路由" as DeclRouter
        component "审核路由" as AuditRouter
        component "预审路由" as PrecheckRouter
        component "排名路由" as RankRouter
        component "报表路由" as ReportRouter
        component "规则路由" as RuleRouter
    }

    package "服务层 (Service)" {
        component "认证服务" as AuthService
        component "证书服务" as CertService
        component "OCR引擎(本地)" as OCREngine
        component "规则服务" as RuleService
        component "核算服务" as ScoreService
        component "申报服务" as DeclService
        component "审核服务" as AuditService
        component "预审引擎(本地)" as PrecheckEngine
        component "合规检测服务" as ComplianceService
        component "排名服务" as RankService
        component "报表服务" as ReportService
    }

    package "数据访问层 (Repository)" {
        component "用户Repo" as UserRepo
        component "证书Repo" as CertRepo
        component "规则Repo" as RuleRepo
        component "申报Repo" as DeclRepo
        component "审核Repo" as AuditRepo
        component "排名Repo" as RankRepo
        component "预审Repo" as PrecheckRepo
    }

    package "公共基础 (Common)" {
        component "JWT认证中间件" as JWT
        component "权限装饰器" as Permission
        component "结构化日志" as Logger
        component "统一异常/错误码" as Exception
        component "配置中心" as Config
        component "审计日志" as AuditLog
        component "脱敏工具" as Desensitize
        component "文件存储管理" as FileStorage
        component "Redis客户端" as RedisClient
    }
}

database "OpenGauss" as DB
database "Redis" as Cache
storage "文件存储" as FS

StudentView --> HttpClient
TeacherView --> HttpClient
AdminView --> HttpClient
HttpClient --> AuthRouter
HttpClient --> CertRouter
HttpClient --> DeclRouter
HttpClient --> AuditRouter
HttpClient --> PrecheckRouter
HttpClient --> RankRouter
HttpClient --> ReportRouter
HttpClient --> RuleRouter

AuthRouter --> AuthService
CertRouter --> CertService
DeclRouter --> DeclService
AuditRouter --> AuditService
PrecheckRouter --> PrecheckEngine
RankRouter --> RankService
ReportRouter --> ReportService
RuleRouter --> RuleService

CertService --> OCREngine
CertService --> FileStorage
ScoreService --> RuleService
DeclService --> ScoreService
AuditService --> AuditLog
PrecheckEngine --> ComplianceService
PrecheckEngine --> RuleService
RankService --> ScoreService
ReportService --> RankService
RuleService --> RedisClient

AuthService --> UserRepo
CertService --> CertRepo
RuleService --> RuleRepo
DeclService --> DeclRepo
AuditService --> AuditRepo
RankService --> RankRepo
PrecheckEngine --> PrecheckRepo

UserRepo --> DB
CertRepo --> DB
RuleRepo --> DB
DeclRepo --> DB
AuditRepo --> DB
RankRepo --> DB
PrecheckRepo --> DB
RedisClient --> Cache
FileStorage --> FS

@enduml
```

**模块职责与配置项说明**：

| 模块 | 职责 | 关键配置项 |
|------|------|-----------|
| auth | 登录认证、JWT签发/校验、角色权限 | JWT密钥、令牌有效期 |
| certificate | 证书上传、OCR识别、结果核对 | 允许格式白名单、大小上限(10MB)、OCR超时(10s) |
| rule | 加分规则CRUD、缓存读写、规则匹配 | 缓存TTL、匹配策略 |
| score | 加分计算、类别封顶、明细生成 | — |
| declaration | 申报生成、提交/撤回、查询 | 申报学期标识 |
| audit | 在线审核、批量审核、记录留存 | 审核权限映射 |
| precheck | 本地AI预审、5项检查、分级报告 | 单次上限(50份)、预审超时(30s) |
| compliance | 重复检测、不合规识别、合规报告 | 证书编号标准化规则 |
| ranking | 多维度排名、并列处理、刷新 | 排名超时阈值 |
| report | Excel生成、范围选择、命名 | 导出上限(10000人) |
| common | 日志/异常/配置/审计/脱敏/文件存储 | 日志级别、文件存储根目录 |

### 2.1.3 实现设计文档

#### （1）申报状态机设计

申报记录的状态流转是系统核心业务流程，采用有限状态机约束合法流转路径，防止非法状态跃迁。

```plantuml
@startuml
title 申报记录状态机

[*] --> 草稿 : 创建申报表

草稿 --> 待审核 : 学生提交
待审核 --> 草稿 : 学生撤回
待审核 --> 已通过 : 教师审核通过
待审核 --> 已驳回 : 教师审核驳回(必填意见)

已通过 --> [*]
已驳回 --> [*]

note right of 草稿 : 可编辑、可增删证书\n可重新提交
note right of 待审核 : 不可直接修改\n仅可撤回回草稿\n等待教师审核
note right of 已通过 : 终态\n加分计入综测总分\n参与排名
note right of 已驳回 : 终态\n可查看驳回意见\n加分不计入排名

@enduml
```

**状态流转规则**：
- `草稿→待审核`：触发条件为学生提交，前置条件为申报包含至少1份已核算证书；提交后通知负责班级教师。
- `待审核→草稿`：触发条件为学生撤回；仅"待审核"状态可撤回。
- `待审核→已通过`：触发条件为教师审核通过；需校验教师对该班级有审核权限且申报未被他人处理。
- `待审核→已驳回`：触发条件为教师审核驳回且驳回意见非空。
- `已通过`/`已驳回`为终态，不可再流转；排名与报表仅计入"已通过"加分。

#### （2）证书材料处理流程（上传→OCR→核算→申报）

```plantuml
@startuml
title 证书材料处理主流程

start
:学生选择证书文件;
:校验格式(JPG/JPEG/PNG/PDF);
if (格式合法?) then (是)
  :校验大小(≤10MB);
  if (大小合法?) then (是)
    :计算文件哈希;
    if (同学生短时重复哈希?) then (是)
      :拒绝: 提示勿重复提交;
      stop
    else (否)
      :写入本地文件存储;
      :保存材料记录(绑定学生);
      :触发本地OCR识别;
      if (识别成功?) then (是)
        :返回识别结果+置信度;
        :学生核对/修改;
        :查询加分规则(缓存优先);
        if (匹配到规则?) then (是)
          :计算加分(含类别封顶);
          :展示核算明细;
          :学生可纳入申报表;
        else (否)
          :提示无对应加分规则;
        endif
      else (否)
        :提示手动填写证书信息;
      endif
    endif
  else (否)
    :拒绝: 文件超限;
    stop
  endif
else (否)
  :拒绝: 格式不支持;
  stop
endif
stop

@enduml
```

#### （3）教师AI预审流程（本地模拟）

```plantuml
@startuml
title 教师AI预审流程(本地规则引擎)

start
:教师选择待审核申报批次;
if (数量 ≤ 50?) then (是)
  :查询批次证书材料;
  while (遍历每份材料) is (未处理完)
    :检查1 信息完整性;
    :检查2 证书有效期;
    :检查3 规则匹配性;
    :检查4 重复证书检测;
    :检查5 材料形式合规性;
    if (存在致命问题?) then (是)
      :结果=不通过;
    elseif (存在非致命问题?) then (是)
      :结果=警告;
    else (否)
      :结果=通过;
    endif
  endwhile (处理完)
  :汇总生成预审报告;
  :保存预审报告(不改申报状态);
  :返回报告给教师;
else (否)
  :拒绝: 提示分批处理;
endif
stop

@enduml
```

**扩展点设计**：
- **OCR引擎扩展点**：定义 `OCREngineInterface`，当前默认实现为 `LocalSimulatedOCREngine`（基于文件名特征与正则规则的模拟识别）。未来接入真实OCR时仅需新增实现类，不影响上层证书服务。
- **预审检查项扩展点**：定义 `PrecheckCheckerInterface`，5项检查各为独立实现类（完整性/有效期/匹配性/重复性/合规性）。新增检查项时实现接口并注册即可，预审引擎自动编排。
- **规则匹配策略扩展点**：定义 `RuleMatcherInterface`，当前默认实现为关键词模糊匹配。可扩展为正则匹配或评分匹配。

#### （4）审核事务设计

审核操作涉及申报状态更新与审核记录写入两个数据操作，必须保证原子性。

```plantuml
@startuml
title 审核事务设计

start
:开启数据库事务;
:校验教师对该班级审核权限;
if (有权限?) then (是)
  :查询申报当前状态;
  if (状态=待审核?) then (是)
    if (操作=驳回?) then (是)
      if (驳回意见非空?) then (是)
        :更新申报状态=已驳回;
        :写入审核记录(意见);
        :写入审计日志;
        :提交事务;
        :通知学生(异步);
      else (否)
        :回滚事务;
        :返回: 请填写驳回原因;
      endif
    else (通过)
      :更新申报状态=已通过;
      :写入审核记录;
      :写入审计日志;
      :提交事务;
      :通知学生(异步);
    endif
  else (否)
    :回滚事务;
    :返回: 申报已被处理;
  endif
else (否)
  :回滚事务;
  :记录越权日志;
  :返回: 无审核权限;
endif
stop

@enduml
```

**事务边界**：权限校验→状态校验→状态更新→记录写入→审计日志均在同一事务内，任一步骤失败则整体回滚，保证审核状态与记录的一致性。学生通知为事务提交后异步发送，不阻塞审核响应。
## 2.2 接口设计

### 2.2.1 总体设计

系统采用 **RESTful 风格 + 统一版本前缀 `/api/v1`** 组织接口。按角色划分为三组路由前缀，通过 JWT 中间件统一鉴权、权限装饰器按角色隔离，实现 spec.md 4.3 规则2 的角色权限隔离要求。

**接口分类依据**：
- `/api/v1/auth/*`：认证接口，无需登录即可访问（仅 login）。
- `/api/v1/student/*`：学生端接口，需学生角色 JWT。
- `/api/v1/teacher/*`：教师端接口，需教师角色 JWT，且按负责班级做数据级权限过滤。
- `/api/v1/admin/*`：管理端接口，需管理员角色 JWT。

**统一响应契约**：所有接口返回统一信封结构，保证类型安全。

```
{
  "code": 0,            // 0表示成功，非0为错误码
  "message": "success", // 描述信息
  "data": T,            // 泛型业务数据，失败时为null
  "request_id": "xxx"   // 请求追踪ID
}
```

**接口总览表**：

| 分组 | 接口 | 方法 | 用途 | 稳定性 |
|------|------|------|------|--------|
| 认证 | /auth/login | POST | 登录获取JWT | 稳定 |
| 认证 | /auth/profile | GET | 获取当前用户信息 | 稳定 |
| 学生-证书 | /student/certificates | GET | 我的证书列表 | 稳定 |
| 学生-证书 | /student/certificates/upload | POST | 上传证书文件 | 稳定 |
| 学生-证书 | /student/certificates/{id} | GET | 证书详情(含OCR结果) | 稳定 |
| 学生-证书 | /student/certificates/{id}/ocr-result | PUT | 修改OCR识别结果 | 稳定 |
| 学生-申报 | /student/declarations | GET | 我的申报列表 | 稳定 |
| 学生-申报 | /student/declarations/generate | POST | 生成申报表预览 | 稳定 |
| 学生-申报 | /student/declarations/{id} | GET | 申报详情 | 稳定 |
| 学生-申报 | /student/declarations/{id}/submit | POST | 提交申报 | 稳定 |
| 学生-申报 | /student/declarations/{id}/withdraw | POST | 撤回申报 | 稳定 |
| 教师-审核 | /teacher/declarations/pending | GET | 待审核申报列表 | 稳定 |
| 教师-审核 | /teacher/declarations/{id} | GET | 申报审核详情 | 稳定 |
| 教师-审核 | /teacher/declarations/{id}/approve | POST | 审核通过 | 稳定 |
| 教师-审核 | /teacher/declarations/{id}/reject | POST | 审核驳回 | 稳定 |
| 教师-审核 | /teacher/declarations/batch-approve | POST | 批量通过 | 稳定 |
| 教师-预审 | /teacher/precheck | POST | 触发AI预审 | 稳定 |
| 教师-预审 | /teacher/precheck/{batch_id} | GET | 查看预审报告 | 稳定 |
| 教师-排名 | /teacher/ranking | GET | 查看排名 | 稳定 |
| 教师-排名 | /teacher/ranking/calculate | POST | 计算并刷新排名 | 稳定 |
| 教师-报表 | /teacher/reports/export | POST | 导出Excel报表 | 稳定 |
| 管理-规则 | /admin/rules | GET | 加分规则列表 | 稳定 |
| 管理-规则 | /admin/rules | POST | 新增加分规则 | 稳定 |
| 管理-规则 | /admin/rules/{id} | PUT | 修改加分规则 | 稳定 |
| 管理-规则 | /admin/rules/{id} | DELETE | 删除加分规则 | 稳定 |

**接口变更策略**：所有接口携带 `/api/v1` 版本前缀；字段新增视为兼容变更（旧客户端忽略新字段）；字段删除或语义变更需发布 `/api/v2` 并保留 v1 至少一个学期（spec.md 4.5规则3）。

### 2.2.2 接口清单

#### 2.2.2.1 认证接口

**POST /api/v1/auth/login**

```
请求体: LoginRequest
响应体: LoginResponse

class LoginRequest:
    username: str        # 学号或工号
    password: str        # 密码(传输层HTTPS加密)

class LoginResponse:
    token: str           # JWT令牌
    role: Literal["student", "teacher", "admin"]
    user_info: UserInfo  # 脱敏后的用户信息
```

- **业务说明**：用户登录，校验账号密码后签发 JWT，角色决定可访问的接口组。
- **前置条件**：账号状态为"正常"。
- **后置条件**：返回 JWT，后续请求携带 `Authorization: Bearer <token>`。
- **异常映射**：账号不存在/密码错误→code=1001；账号禁用→code=1002。
- **调用示例**：

```python
# 后端路由签名(FastAPI)
@router.post("/auth/login", response_model=ApiResponse[LoginResponse])
async def login(req: LoginRequest) -> ApiResponse[LoginResponse]: ...
```

**GET /api/v1/auth/profile**

```
响应体: UserInfo  # 当前登录用户脱敏信息
```

- **业务说明**：获取当前登录用户信息，用于前端初始化角色与权限。
- **前置条件**：携带有效 JWT。
- **后置条件**：无状态变更。
- **异常映射**：令牌无效/过期→code=1003。

#### 2.2.2.2 证书材料接口（学生端）

**POST /api/v1/student/certificates/upload**

```
请求体: multipart/form-data
    file: UploadFile      # 证书文件(JPG/JPEG/PNG/PDF, ≤10MB)
响应体: CertificateUploadResponse

class CertificateUploadResponse:
    material_id: str              # 材料ID
    ocr_status: Literal["待识别", "识别成功", "识别失败"]
    ocr_result: OcrResult | None  # 自动触发OCR后的识别结果
    confidence: dict[str, Literal["高","中","低"]]  # 各字段置信度

class OcrResult:
    cert_name: str | None
    issuing_org: str | None
    obtain_date: str | None       # YYYY-MM-DD
    cert_number: str | None
```

- **业务说明**：学生上传证书文件，系统校验格式与大小、计算哈希去重、存储文件、绑定学生、自动触发本地OCR识别并返回结果。覆盖 spec.md 5.1 + 5.2。
- **前置条件**：学生角色 JWT；文件格式 ∈ {JPG,JPEG,PNG,PDF}；文件大小 ≤ 10MB；同一学生1分钟内未上传相同哈希文件。
- **后置条件**：文件写入本地存储；材料记录落库（绑定当前学生）；OCR识别状态更新。
- **异常映射**：格式不支持→4001；大小超限→4002；重复文件→4004；存储不足→5001；OCR失败→4101；OCR超时→4102。
- **调用示例**：

```python
@router.post("/student/certificates/upload", response_model=ApiResponse[CertificateUploadResponse])
async def upload_certificate(
    file: UploadFile = File(...),
    current_user: StudentUser = Depends(get_current_student)
) -> ApiResponse[CertificateUploadResponse]: ...
```

**GET /api/v1/student/certificates**

```
查询参数: ocr_status?(str)  # 可选状态过滤
响应体: list[CertificateSummary]
```

- **业务说明**：查询当前学生的证书材料列表。
- **前置条件**：学生角色 JWT。
- **后置条件**：无。
- **异常映射**：无。

**GET /api/v1/student/certificates/{material_id}**

```
路径参数: material_id(str)
响应体: CertificateDetail  # 含OCR结果、置信度、匹配加分项、核算明细
```

- **业务说明**：查看单份证书详情，含识别结果与加分核算明细。
- **前置条件**：材料归属于当前学生。
- **异常映射**：材料不存在→4005；无权访问他人材料→4701。

**PUT /api/v1/student/certificates/{material_id}/ocr-result**

```
请求体: OcrResultUpdate
响应体: CertificateDetail

class OcrResultUpdate:
    cert_name: str
    issuing_org: str
    obtain_date: str
    cert_number: str | None
```

- **业务说明**：学生核对并修改OCR识别结果，覆盖 spec.md 5.2.1规则3。修改后重新触发加分核算。
- **前置条件**：材料归属于当前学生；材料未被纳入已提交（非草稿）申报。
- **后置条件**：识别字段更新；重新匹配加分规则并刷新核算明细。
- **异常映射**：材料已锁定(已纳入待审核申报)→4006。

#### 2.2.2.3 申报接口（学生端）

**POST /api/v1/student/declarations/generate**

```
请求体: DeclarationGenerateRequest
响应体: DeclarationPreview

class DeclarationGenerateRequest:
    material_ids: list[str]   # 纳入申报的证书材料ID列表(≥1)
    semester: str             # 学年学期, 如"2026-2027-1"

class DeclarationPreview:
    declaration_id: str       # 草稿申报ID(首次生成创建, 再次生成更新)
    student_info: StudentInfo
    items: list[DeclarationItem]
    total_score: float

class DeclarationItem:
    material_id: str
    cert_name: str
    score_items: list[ScoreItem]  # 该证书的加分项

class ScoreItem:
    rule_name: str
    category: str
    score: float
```

- **业务说明**：根据学生选择的已核算证书自动生成申报表预览，覆盖 spec.md 5.4.1规则1/2。
- **前置条件**：material_ids 非空且均归属于当前学生且已完成加分核算。
- **后置条件**：创建或更新草稿申报记录。
- **异常映射**：材料列表为空→4302；材料未核算→4303。

**POST /api/v1/student/declarations/{declaration_id}/submit**

```
响应体: DeclarationSubmitResponse

class DeclarationSubmitResponse:
    declaration_id: str
    status: Literal["待审核"]
    submit_time: str
```

- **业务说明**：学生提交申报表，状态由"草稿"变更为"待审核"，通知负责班级教师。覆盖 spec.md 5.4.1规则3。
- **前置条件**：申报状态为"草稿"；申报包含至少1份证书材料。
- **后置条件**：状态→待审核；记录申报时间；异步通知教师。
- **异常映射**：状态非草稿→4301(重复提交)；无证书材料→4302；数据库写入失败→5002。

**POST /api/v1/student/declarations/{declaration_id}/withdraw**

```
响应体: DeclarationWithdrawResponse
```

- **业务说明**：学生撤回待审核申报，状态回退为"草稿"。覆盖 spec.md 5.4.1规则5。
- **前置条件**：申报状态为"待审核"。
- **后置条件**：状态→草稿；可重新编辑提交。
- **异常映射**：状态非待审核→4304(仅待审核可撤回)。

**GET /api/v1/student/declarations** / **GET /api/v1/student/declarations/{id}**

- **业务说明**：查询我的申报列表（含审核状态）与申报详情（含审核意见）。覆盖 spec.md 5.5。
- **前置条件**：学生角色 JWT；详情接口需申报归属于当前学生。
- **异常映射**：申报不存在→4305。

#### 2.2.2.4 审核接口（教师端）

**GET /api/v1/teacher/declarations/pending**

```
查询参数: class_name?(str), page?(int), size?(int)
响应体: PageResult[PendingDeclarationSummary]
```

- **业务说明**：查询当前教师负责班级的待审核申报列表。覆盖 spec.md 5.10.1。
- **前置条件**：教师角色 JWT。
- **后置条件**：无。仅返回教师负责班级的数据（数据级权限过滤）。

**POST /api/v1/teacher/declarations/{declaration_id}/approve**

```
请求体: ApproveRequest(可选审核备注)
响应体: AuditResultResponse

class ApproveRequest:
    remark: str | None    # 通过时备注可为空

class AuditResultResponse:
    declaration_id: str
    status: Literal["已通过"]
    audit_time: str
```

- **业务说明**：教师审核通过单份申报。覆盖 spec.md 5.10.1规则1。
- **前置条件**：申报状态为"待审核"；申报学生属于当前教师负责班级；教师非该申报提交人。
- **后置条件**：状态→已通过；写入审核记录(不可篡改)；写入审计日志；异步通知学生。
- **异常映射**：无审核权限→4701；申报已被处理→4702；审核自己申报→4703；数据库异常→5003。

**POST /api/v1/teacher/declarations/{declaration_id}/reject**

```
请求体: RejectRequest
响应体: AuditResultResponse

class RejectRequest:
    opinion: str          # 驳回意见, 必填非空
```

- **业务说明**：教师审核驳回，驳回意见必填。覆盖 spec.md 5.10.1规则2。
- **前置条件**：申报状态为"待审核"；权限校验同通过；opinion 非空。
- **后置条件**：状态→已驳回；保存驳回意见；写入审核记录与审计日志；异步通知学生。
- **异常映射**：驳回意见为空→4704；其余同 approve。

**POST /api/v1/teacher/declarations/batch-approve**

```
请求体: BatchApproveRequest
响应体: BatchAuditResult

class BatchApproveRequest:
    declaration_ids: list[str]   # 申报ID列表

class BatchAuditResult:
    succeeded: list[str]
    failed: list[BatchFailItem]  # 失败项含原因
```

- **业务说明**：批量审核通过。覆盖 spec.md 5.10.1规则3。批量驳回不支持，需逐份填写意见。
- **前置条件**：各申报均满足 approve 的前置条件。
- **后置条件**：逐份事务处理，部分失败不影响其他成功项。
- **异常映射**：逐项返回成功/失败及原因。

#### 2.2.2.5 AI预审接口（教师端）

**POST /api/v1/teacher/precheck**

```
请求体: PrecheckRequest
响应体: PrecheckBatchResponse

class PrecheckRequest:
    declaration_ids: list[str]   # 待预审申报ID, ≤50

class PrecheckBatchResponse:
    batch_id: str
    results: list[PrecheckItemResult]

class PrecheckItemResult:
    declaration_id: str
    verdict: Literal["通过", "警告", "不通过"]
    checks: list[CheckDetail]    # 5项检查明细

class CheckDetail:
    check_name: Literal["信息完整性","证书有效期","规则匹配性","重复证书检测","材料形式合规性"]
    passed: bool
    problem: str | None
    suggestion: str | None
```

- **业务说明**：教师触发本地AI预审，对批量材料执行5项检查并分级。覆盖 spec.md 5.6。预审仅产出报告，不改变申报状态。
- **前置条件**：declaration_ids 数量 ≤ 50；各申报属于教师负责班级。
- **后置条件**：保存预审报告；申报状态不变。
- **异常映射**：数量超限→4401；预审引擎异常→4402；部分材料失败→该项标记"预审失败"。

**GET /api/v1/teacher/precheck/{batch_id}**

- **业务说明**：查看历史预审报告（含重复证书清单与不合规材料清单）。覆盖 spec.md 5.7。
- **前置条件**：batch_id 属于当前教师发起的预审。
- **异常映射**：报告不存在→4403。

#### 2.2.2.6 排名接口（教师端）

**POST /api/v1/teacher/ranking/calculate**

```
请求体: RankingRequest
响应体: RankingResponse

class RankingRequest:
    scope: Literal["班级", "专业", "年级"]
    scope_value: str          # 如"A班"/"计算机专业"/"2026级"
    semester: str

class RankingResponse:
    scope: str
    scope_value: str
    rankings: list[RankingEntry]
    calculate_time: str

class RankingEntry:
    student_no: str
    student_name: str
    class_name: str
    total_score: float
    rank: int               # 并列同名次
```

- **业务说明**：按班级/专业/年级维度计算综测总分与排名，仅计入"已通过"加分。覆盖 spec.md 5.8。
- **前置条件**：教师角色 JWT；scope_value 在教师可查询范围内。
- **后置条件**：保存排名记录；返回排名列表。
- **异常映射**：范围无数据→4502(返回空列表)；计算超时→4501。

**GET /api/v1/teacher/ranking**

```
查询参数: scope(str), scope_value(str), semester(str)
响应体: RankingResponse
```

- **业务说明**：查询已计算的排名结果（不重新计算）。
- **异常映射**：无排名记录→4503。

#### 2.2.2.7 报表导出接口（教师端）

**POST /api/v1/teacher/reports/export**

```
请求体: ReportExportRequest
响应体: 文件流(application/vnd.openxmlformats-officedocument.spreadsheetml.sheet)

class ReportExportRequest:
    scope: Literal["班级", "专业"]
    scope_values: list[str]   # 支持多班级/多专业
    semester: str
```

- **业务说明**：导出 Excel 报表(.xlsx)，含学生姓名/学号/班级/各证书加分明细/总分/排名，表头加粗、按排名升序、按班级分区。覆盖 spec.md 5.9。
- **前置条件**：所选范围有已通过加分数据；学生数 ≤ 10000。
- **后置条件**：生成文件流返回前端下载；文件名格式"综测排名_范围_YYYYMMDD.xlsx"。
- **异常映射**：数据为空→4603；生成失败→4601；数据量过大→4602。

#### 2.2.2.8 加分规则管理接口（管理端）

**GET /api/v1/admin/rules** / **POST /api/v1/admin/rules** / **PUT /api/v1/admin/rules/{id}** / **DELETE /api/v1/admin/rules/{id}**

```
请求体(POST/PUT): RuleCreateRequest
响应体: RuleInfo

class RuleCreateRequest:
    rule_name: str
    match_cert_name: str        # 适用证书名称关键词
    match_org: str | None       # 适用机构, None表示不限
    score_value: float          # 加分分值, 0.5的倍数
    category: Literal["学科竞赛","文体活动","社会实践","荣誉称号","其他"]
    category_cap: float         # 类别上限
    valid_months: int | None    # 有效期月数, None表示长期
    status: Literal["启用","禁用"]

class RuleInfo:
    rule_id: str
    # ...上述字段 + cached: bool  # 缓存标志
```

- **业务说明**：管理员维护加分规则。覆盖 spec.md 6.4。增删改后同步刷新 Redis 缓存与缓存标志位。
- **前置条件**：管理员角色 JWT；score_value > 0 且为 0.5 倍数；category_cap > 0。
- **后置条件**：规则落库；同步刷新 Redis 缓存；存量已审核通过申报不受影响（spec.md 4.5规则2）。
- **异常映射**：规则参数非法→4801；规则不存在→4802。

**统一错误码汇总**：

| 错误码 | 含义 | HTTP状态 |
|--------|------|---------|
| 0 | 成功 | 200 |
| 1001 | 账号或密码错误 | 401 |
| 1002 | 账号已禁用 | 403 |
| 1003 | 令牌无效/过期 | 401 |
| 4001 | 不支持的文件格式 | 400 |
| 4002 | 文件大小超限 | 400 |
| 4003 | 上传中断 | 400 |
| 4004 | 重复文件上传 | 409 |
| 4005 | 材料不存在 | 404 |
| 4006 | 材料已锁定 | 409 |
| 4101 | OCR识别失败 | 422 |
| 4102 | OCR识别超时 | 408 |
| 4201 | 加分规则异常 | 422 |
| 4301 | 重复提交申报 | 409 |
| 4302 | 申报无证书材料 | 400 |
| 4303 | 材料未完成核算 | 422 |
| 4304 | 仅待审核可撤回 | 409 |
| 4305 | 申报不存在 | 404 |
| 4401 | 预审数量超限 | 400 |
| 4402 | 预审引擎异常 | 500 |
| 4403 | 预审报告不存在 | 404 |
| 4501 | 排名计算超时 | 408 |
| 4502 | 排名范围无数据 | 200(空列表) |
| 4503 | 无排名记录 | 404 |
| 4601 | Excel生成失败 | 500 |
| 4602 | 导出数据量过大 | 413 |
| 4603 | 导出数据为空 | 422 |
| 4701 | 无审核权限 | 403 |
| 4702 | 申报已被处理 | 409 |
| 4703 | 不能审核自己申报 | 403 |
| 4704 | 驳回意见为空 | 400 |
| 4801 | 规则参数非法 | 422 |
| 4802 | 规则不存在 | 404 |
| 5001 | 存储空间不足 | 500 |
| 5002 | 申报提交数据库异常 | 500 |
| 5003 | 审核数据库异常 | 500 |
## 2.3 数据模型

### 2.3.1 设计目标

数据模型需支撑 spec.md 第5章全部核心能力与第6章数据约束，具体目标如下：

**需支持的业务场景**：
1. 学生证书材料的上传、OCR识别、加分核算全流程数据流转。
2. 申报表从草稿到终态（已通过/已驳回）的状态机管理。
3. 教师审核、AI预审、重复检测、合规检查的结果留存与查询。
4. 班级/专业/年级多维度综测总分汇总与并列排名计算。
5. Excel报表数据组装（仅含已通过加分）。
6. 加分规则的 Redis 缓存同步与缓存标志管理。

**性能与容量目标**：
- 单班级 ≤ 100 人排名计算 ≤ 5 秒（spec.md 4.1规则4）。
- 加分核算 ≤ 2 秒，规则匹配走 Redis 缓存优先（spec.md 4.1规则3）。
- 并发上传 ≥ 50（spec.md 4.1规则7），证书材料表需支持高并发写入。
- 报表导出 ≤ 10 秒，单次 ≤ 10000 人（spec.md 4.1规则5、5.9.3异常3）。

**扩展性目标**：
- 领域对象与存储解耦：先定义领域模型，再映射 OpenGauss 表结构，便于未来替换存储。
- 加分规则支持模糊匹配关键词配置，新增证书类型无需改代码。
- OCR引擎与预审检查项均为接口化设计，支持扩展实现。

**与存量数据兼容策略**：
- 本项目为新建，无存量数据迁移问题。
- 加分规则变更时，存量已审核通过申报记录不重新核算（spec.md 4.5规则2），通过审核记录与申报记录快照加分明细实现兼容。

**安全与合规目标**：
- 全部业务数据经 OpenGauss TDE 透明加密存储，应用层无感知（spec.md 4.3规则3）。
- 敏感信息（身份证号等）在日志与响应中脱敏（spec.md 4.3规则8）。
- 审核记录与审计日志一经写入不可篡改（spec.md 5.10.1规则5）。

### 2.3.2 模型实现

以下为核心领域对象类图，展示对象属性、方法签名与关系。类图仅显示业务属性与方法签名，不包含技术主键的访问修饰符；关系线标注多重性。技术字段（如 id、create_time）在注释中说明持久化策略。

```plantuml
@startuml
title 核心领域模型类图

skinparam classAttributeIconSize 0

enum AccountStatus {
    正常
    禁用
}

enum Role {
    STUDENT
    TEACHER
    ADMIN
}

enum OcrStatus {
    待识别
    识别中
    识别成功
    识别失败
}

enum DuplicateFlag {
    正常
    重复_无效
}

enum ScoreCategory {
    学科竞赛
    文体活动
    社会实践
    荣誉称号
    其他
}

enum DeclarationStatus {
    草稿
    待审核
    已通过
    已驳回
}

enum AuditResult {
    通过
    驳回
}

enum PrecheckVerdict {
    通过
    警告
    不通过
}

enum RankingScope {
    班级
    专业
    年级
}

class StudentUser {
    student_no: str
    name: str
    class_name: str
    major: str
    grade: str
    account_status: AccountStatus
    --
    can_upload() : bool
}

class TeacherUser {
    teacher_no: str
    name: str
    responsible_classes: list[str]
    role: Role
    account_status: AccountStatus
    --
    can_audit(class_name: str) : bool
}

class CertificateMaterial {
    material_id: str
    student_no: str
    file_path: str
    file_format: str
    file_size: int
    file_hash: str
    upload_time: datetime
    ocr_status: OcrStatus
    cert_name: str
    issuing_org: str
    obtain_date: str
    cert_number: str
    confidence: dict
    duplicate_flag: DuplicateFlag
    --
    is_identified() : bool
    is_duplicate() : bool
}

class ScoreRule {
    rule_id: str
    rule_name: str
    match_cert_name: str
    match_org: str
    score_value: float
    category: ScoreCategory
    category_cap: float
    valid_months: int
    status: str
    cached: bool
    --
    matches(cert_name: str, org: str) : bool
    is_expired(obtain_date: str) : bool
}

class ScoreDetail {
    detail_id: str
    material_id: str
    rule_id: str
    rule_name: str
    category: ScoreCategory
    score: float
    capped: bool
}

class Declaration {
    declaration_id: str
    student_no: str
    material_ids: list[str]
    total_score: float
    status: DeclarationStatus
    submit_time: datetime
    semester: str
    --
    can_submit() : bool
    can_withdraw() : bool
    can_edit() : bool
}

class AuditRecord {
    audit_id: str
    declaration_id: str
    teacher_no: str
    result: AuditResult
    opinion: str
    audit_time: datetime
    precheck_report_id: str
}

class PrecheckReport {
    report_id: str
    batch_no: str
    declaration_id: str
    verdict: PrecheckVerdict
    check_details: list[CheckDetail]
    precheck_time: datetime
}

class CheckDetail {
    check_name: str
    passed: bool
    problem: str
    suggestion: str
}

class RankingRecord {
    ranking_id: str
    scope: RankingScope
    scope_value: str
    student_no: str
    total_score: float
    rank: int
    calculate_time: datetime
    semester: str
}

class AuditLog {
    log_id: str
    operator: str
    operation: str
    target: str
    operate_time: datetime
    detail: str
}

StudentUser "1" -- "0..*" CertificateMaterial : 拥有
StudentUser "1" -- "0..*" Declaration : 发起
TeacherUser "1" -- "0..*" AuditRecord : 执行
TeacherUser "1" -- "0..*" AuditLog : 产生
CertificateMaterial "1" -- "0..*" ScoreDetail : 核算产出
ScoreRule "1" -- "0..*" ScoreDetail : 定义
Declaration "1" -- "0..1" AuditRecord : 被审核
Declaration "1" -- "0..*" PrecheckReport : 被预审
PrecheckReport "1" -- "5" CheckDetail : 包含
StudentUser "1" -- "0..*" RankingRecord : 参与排名

note bottom of StudentUser
  持久化: OpenGauss表 student_user
  技术字段: id(PK), create_time, update_time
  student_no 唯一索引, TDE加密
end note

note bottom of CertificateMaterial
  持久化: OpenGauss表 certificate_material
  技术字段: id(PK), create_time
  file_hash 唯一索引(同学生维度)
  证书信息字段 TDE加密
end note

note bottom of ScoreRule
  持久化: OpenGauss表 score_rule
  + Redis缓存(按 match_cert_name 索引)
  cached 字段标识缓存同步状态
end note

note bottom of Declaration
  持久化: OpenGauss表 declaration
  状态机: 草稿→待审核→已通过/已驳回
  material_ids 以关联表存储(多对多)
end note

note bottom of AuditRecord
  持久化: OpenGauss表 audit_record
  不可篡改: 仅允许INSERT, 禁止UPDATE/DELETE
end note

note bottom of RankingRecord
  持久化: OpenGauss表 ranking_record
  按 (scope, scope_value, semester) 联合索引
  每次计算刷新覆盖同范围记录
end note

@enduml
```

**对象关系说明**：

| 关系 | 多重性 | 说明 |
|------|--------|------|
| StudentUser → CertificateMaterial | 1 : 0..* | 一个学生可上传多份证书，证书通过 student_no 关联 |
| StudentUser → Declaration | 1 : 0..* | 一个学生可发起多次申报（不同学期） |
| TeacherUser → AuditRecord | 1 : 0..* | 一个教师可执行多次审核 |
| CertificateMaterial → ScoreDetail | 1 : 0..* | 一份证书经核算可产生多个加分项（单证书多加分项） |
| ScoreRule → ScoreDetail | 1 : 0..* | 一条规则可被多份证书匹配引用 |
| Declaration → AuditRecord | 1 : 0..1 | 一份申报最多有一条审核记录（终态时存在） |
| Declaration → PrecheckReport | 1 : 0..* | 一份申报可被多次预审 |
| PrecheckReport → CheckDetail | 1 : 5 | 每份预审报告固定包含5项检查明细 |
| StudentUser → RankingRecord | 1 : 0..* | 一个学生在不同范围/学期有多条排名记录 |

**对象创建与销毁策略**：
- **StudentUser / TeacherUser**：由管理员创建，账号状态可禁用但不可物理删除（保留历史申报关联）。
- **CertificateMaterial**：学生上传时创建，文件同步写入本地存储；重复文件不创建新记录。材料记录不删除，重复标记为"重复-无效"。
- **ScoreDetail**：核算时创建，证书识别结果修改时重新生成（先删后插）。已审核通过申报关联的核算明细不可重新生成（快照保护）。
- **Declaration**：生成申报表时创建草稿，提交/撤回仅更新状态，不删除记录（永久保留，spec.md 5.5.1规则4）。
- **AuditRecord**：审核时创建，仅 INSERT 禁止 UPDATE/DELETE，保证不可篡改。
- **PrecheckReport / CheckDetail**：预审时创建，仅追加不修改。
- **RankingRecord**：每次计算时按范围先删后插（覆盖刷新），保留最新排名。
- **AuditLog**：关键操作时追加，仅 INSERT 禁止修改。

**持久化策略**：

| 领域对象 | 存储方式 | 加密策略 | 缓存策略 |
|---------|---------|---------|---------|
| StudentUser | OpenGauss 表 | TDE 全表加密 | 不缓存 |
| TeacherUser | OpenGauss 表 | TDE 全表加密 | 不缓存 |
| CertificateMaterial | OpenGauss 表 + 本地文件 | TDE 加密业务字段；文件存储不加密（非敏感） | 不缓存 |
| ScoreRule | OpenGauss 表 | TDE 加密 | Redis 缓存（按证书名称索引，TTL 可配） |
| ScoreDetail | OpenGauss 表 | TDE 加密 | 不缓存 |
| Declaration | OpenGauss 表 + 关联表 | TDE 加密 | 不缓存 |
| AuditRecord | OpenGauss 表 | TDE 加密，仅 INSERT | 不缓存 |
| PrecheckReport | OpenGauss 表（JSON 存检查明细） | TDE 加密 | 不缓存 |
| RankingRecord | OpenGauss 表 | TDE 加密 | 不缓存（按需查询） |
| AuditLog | OpenGauss 表 | TDE 加密，仅 INSERT | 不缓存 |

**加分规则缓存同步设计**：
- 规则增删改时，同步写入/删除 Redis 对应键，并更新 `cached` 标志位。
- 缓存未命中时回源 OpenGauss 查询并回写 Redis。
- Redis 不可用时降级直查数据库并记录告警日志（spec.md 5.3.3异常1），不影响核算可用性。
- 缓存键设计：`rule:match:{cert_name_keyword}` → 规则列表 JSON，支持按证书名称关键词快速检索。

---

**技术选型补充说明**：

| 关注点 | 选型 | 选型理由 |
|--------|------|---------|
| ORM | SQLAlchemy 2.0（异步） | 与 FastAPI 异步生态契合，支持 OpenGauss 驱动，类型安全 |
| 数据校验 | Pydantic v2 | FastAPI 原生集成，请求/响应自动校验，杜绝 any 类型 |
| 认证 | python-jose (JWT) + passlib | 轻量 JWT 签发校验，密码哈希存储 |
| Excel 生成 | openpyxl | 纯 Python 实现 .xlsx 读写，支持表头加粗、多 sheet 分区 |
| 图片处理 | Pillow | 证书图片格式校验与基础处理（非 OCR，仅元信息读取） |
| PDF 解析 | pdfplumber | PDF 文本提取，辅助本地模拟 OCR |
| 文件哈希 | hashlib (SHA-256) | 标准库实现，用于重复文件检测 |
| 日志 | structlog | 结构化日志输出，含时间戳/级别/请求ID/模块/操作人 |
| 配置 | pydantic-settings | 环境变量 + 配置文件外部化，无需改代码即可调参 |
| 前端 UI | Element Plus | Vue3 轻量化组件库，满足学生端/教师端表单与表格需求 |
| 前端状态 | Pinia | Vue3 官方推荐状态管理，轻量 |
| 前端 HTTP | Axios | 请求拦截器统一注入 JWT，响应拦截器统一处理错误码 |

**本地模拟 AI 实现说明**（满足 spec.md 1.4职责边界3、5.2.1规则5、5.6.1规则5）：
- **本地模拟 OCR**：`LocalSimulatedOCREngine` 基于文件名关键词字典 + 正则规则提取证书名称/机构/日期/编号，对图片采用 Pillow 读取元信息、对 PDF 采用 pdfplumber 提取文本后正则匹配。置信度按匹配命中数判定（高/中/低）。全程不发起任何外部网络请求。
- **本地模拟 AI 预审**：`LocalPrecheckEngine` 编排 5 个独立 `Checker` 实现类，分别执行完整性/有效期/匹配性/重复性/合规性检查，均为本地规则判定，无外部依赖。