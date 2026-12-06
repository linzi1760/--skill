# 五大研发引擎使用说明

本 Skill V1.1 提供五类引擎。它们是按需启用的工具，不要求每个项目全部安装或在每次 PR 中全部运行。

| 引擎 | 解决的问题 | 主要工具 | 典型触发条件 |
|---|---|---|---|
| UI Quality Engine | UI 文案、设计基线、真实页面和状态是否符合约束 | `ui_copy_gate.py`、`capture_ui_review.mjs`、`compare_ui_copy_snapshots.py`、`check_ui_design.py` | 新页面、UI改版、文案修改 |
| Change Impact Engine | 修改会影响哪些页面、模块和回归测试 | `change_impact_gate.py` | 公共组件、接口、共享状态、数据模型变化 |
| Business Validation Engine | 商业假设、证据和单位经济是否完整 | `business_validation_gate.py` | 新产品、重大产品方向或商业模式决策 |
| Architecture Decision Engine | 架构选择是否有背景、备选方案和取舍依据 | `architecture_decision_gate.py` | 新系统、架构升级、SSO、数据库或微服务决策 |
| Evidence & Release Engine | 本地证据和交付产物是否真实存在且版本一致 | `release_evidence_gate.py`、`verify_release_evidence.py` | 发布候选、正式交付 |

## 推荐执行顺序

1. 新产品：先商业验证，再记录架构决策和产品设计。
2. 新页面/重大 UI 改版：先出图、确认、规格化，再开发。
3. 既有功能修改：先记录变更范围，再分析影响节点和回归测试。
4. 发布：先运行功能测试和实际页面验收，再检查证据与产物哈希。

## 自动化能力边界

- 引擎能检查结构、路径、哈希、依赖映射和测试状态；不能自动判断所有商业事实或设计是否美观。
- 依赖分析的完整性取决于项目维护的 `impact-map.json`。
- UI 图片哈希只能证明文件未变化，不能证明设计图本身正确。
- 浏览器截图需要绑定同一路由、数据、状态、语言和视口才有可比性。
- 证据文件存在不等于证据结论真实；关键结果仍需独立复核。
