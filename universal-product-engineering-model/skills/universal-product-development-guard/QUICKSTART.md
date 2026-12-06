# 快速接入

## 1. 安装

在 UPEM 仓库根目录执行：

```bash
# Codex
python universal-product-engineering-model/skills/universal-product-development-guard/scripts/install_skill.py --repo "<目标项目绝对路径>" --target codex

# Claude Code
python universal-product-engineering-model/skills/universal-product-development-guard/scripts/install_skill.py --repo "<目标项目绝对路径>" --target claude
```

安装脚本会复制 Skill 及匹配的 UPEM 模型。已有安装默认不覆盖；确认替换时才添加 `--replace`。

## 2. 合并项目规则

将 `templates/AGENTS.md` 中适用内容合并到项目规则文件。保留原有规则和项目特有约束，不要整份覆盖。

## 3. 建立项目资产目录

复制需要的模板到项目的 `.product-assets/`：

- `ui-copy-manifest.json`：UI文案基线。
- `ui-design-policy.json` 与 `ui-design-manifest.json`：页面设计图与UI路径策略。
- `change-scope.json`：本次修改范围。
- `impact-map.json`：模块依赖和回归测试映射。
- `business-case.json`：新产品商业价值分析。
- `architecture-decision.json`：重要架构决策记录。
- `release-evidence.json`：发布证据。

按项目实际情况选择，不要求所有项目一次性启用全部清单。

## 4. UI 任务：先出图，再开发

新页面或重大改版：

1. 捕获现有页面（如有）。
2. 生成设计图并保存到 `docs/design/<design-id>/`。
3. 将设计图转成布局、组件、交互、状态、文案、响应式规格。
4. 展示给用户并取得确认；用户已明确预授权时记录预授权。
5. 运行设计门禁：

```bash
python .agents/skills/universal-product-development-guard/scripts/check_ui_design.py --manifest .product-assets/ui-design-manifest.json --phase implement
```

小范围视觉缺陷或非视觉任务可记录豁免，不需要强制生成完整设计图。

## 5. 变更影响分析

```bash
python .agents/skills/universal-product-development-guard/scripts/change_impact_gate.py --base origin/main --map .product-assets/impact-map.json --strict-unmapped --report artifacts/change-impact.json
```

项目测试执行后，生成 `regression-results.json`，再加 `--results .product-assets/regression-results.json --require-results`，检查受影响测试是否全部通过。

## 6. 商业和架构决策

```bash
python .agents/skills/universal-product-development-guard/scripts/business_validation_gate.py --manifest .product-assets/business-case.json --phase decision
python .agents/skills/universal-product-development-guard/scripts/architecture_decision_gate.py --adr .product-assets/architecture-decision.json --phase accepted
```

前者检查证据与声明的经济计算；后者检查 ADR 是否记录了备选方案、取舍和人工决策。两者都不能替代真实市场验证或架构评审。

## 7. 页面截图和发布证据

需要项目已安装 Playwright：

```bash
node .agents/skills/universal-product-development-guard/scripts/capture_ui_review.mjs http://localhost:3000/route artifacts/ui-review 1440 900
```

发布前：

```bash
python .agents/skills/universal-product-development-guard/scripts/release_evidence_gate.py --manifest .product-assets/release-evidence.json
python .agents/skills/universal-product-development-guard/scripts/verify_release_evidence.py --manifest .product-assets/release-evidence.json --root .
```

## 8. 启用 CI

复制 `templates/ci/upem-quality-gates.yml` 到项目 `.github/workflows/`，按实际安装目录和测试命令调整。配置 UI 路径策略、依赖映射及回归结果生成器后，再将对应状态检查设为必需项。安装 Skill 本身不会修改 GitHub 分支保护。

## 使用边界

UI 文案扫描、依赖映射和证据门禁都有明确覆盖范围。它们不能替代人工设计确认、真实用户操作、完整安全测试和商业价值验证。
