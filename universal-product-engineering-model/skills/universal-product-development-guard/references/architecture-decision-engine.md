# 架构决策引擎

## 目的

把后端框架、应用架构、身份认证、数据、消息、任务和部署方案变成有依据的架构决策，而不是看到某个流行框架就直接采用。

## 架构决策记录（ADR）必须说明

- 决策覆盖的产品、模块和部署边界。
- 业务规模、团队技能、运行环境、预算和约束。
- 需要满足的质量属性：安全、可用性、性能、可维护性、可扩展性等。
- 至少两个真实可行的备选方案（正式接受的重大决策），并为关键结论登记可追溯证据。
- 选择理由、取舍、运维负担、迁移及回滚方式。
- 数据一致性、身份认证、授权、密钥、审计和可观测性安排。
- 采用的官方文档、项目实测或内部约束证据，以及决策负责人和批准依据。

## 后端架构参考

| 模式/框架 | 适用条件 | 需要评估的代价 |
|---|---|---|
| 模块化单体 | 单团队、业务边界清楚、先快速交付 | 模块边界需要代码规则和依赖检查保护 |
| 分层/整洁架构 | 业务逻辑需要与框架、存储和接口解耦 | 抽象层过多会增加简单项目复杂度 |
| 六边形架构 | 外部系统、数据库、模型服务需要可替换适配 | 端口/适配器设计和维护成本 |
| 微服务 | 团队和部署边界独立、需要独立扩缩容或故障隔离 | 分布式事务、网络故障、观测、发布和运维复杂度 |
| 事件驱动 | 多消费者、异步解耦、事件流转或回放有明确需求 | 事件版本、重复投递、顺序、幂等和最终一致性 |
| 工作流/持久化执行 | 长流程、人工审批、跨服务重试和恢复 | 工作流版本、运行时依赖及运维平台 |

## 技术候选，不是强制清单

- Java：Spring Boot、Spring Modulith、Spring Security。
- Python：FastAPI、Django、Celery。
- TypeScript：NestJS。
- .NET：ASP.NET Core。
- 认证/身份：Keycloak、企业现有 IdP、OpenID Connect、SAML 2.0。
- 异步/消息：RabbitMQ、Kafka；按消息模式和规模选择。
- 工作流：Temporal、Flowable；区分持久化执行与业务审批建模。
- 数据：PostgreSQL、MySQL、SQLite；按并发、部署、事务和运维要求选择。
- 迁移：Flyway 或项目生态内等价工具。
- 可观测性：OpenTelemetry 及现有日志/指标/追踪平台。

## SSO 与身份认证边界

- SSO 是跨应用认证体验，不等于所有系统共享同一套业务权限。
- OAuth 2.0 是授权框架；OpenID Connect 在其上提供身份认证；JWT 是令牌格式，不是 SSO 协议。
- Web 登录优先评估 OIDC Authorization Code + PKCE；企业已有 SAML IdP 时评估 SAML 联邦接入。
- 每个业务系统仍需执行服务端授权、资源范围检查和审计。
- 明确会话退出、账号停用、令牌过期/撤销、密钥轮换、MFA、回调地址和跨租户隔离。
- 不使用 OAuth 2.0 Resource Owner Password Credentials（密码授权）模式。

## 使用方式

```bash
python scripts/architecture_decision_gate.py --adr .product-assets/adr-001.json --phase draft
python scripts/architecture_decision_gate.py --adr .product-assets/adr-001.json --phase accepted
```

结构检查通过只说明 ADR 字段及决策记录完整，不代表所选架构一定最优。重大决策仍需结合业务约束、原型验证和运维能力评审。
