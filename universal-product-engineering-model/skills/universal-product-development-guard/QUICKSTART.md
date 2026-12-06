# 5分钟快速接入

## 1. 安装到当前项目

在完整 UPEM 仓库根目录执行：

```bash
python skills/universal-product-development-guard/scripts/install_skill.py --repo "." --target codex
```

Claude Code 将 `--target codex` 改为 `--target claude`。

## 2. 合并项目规则

打开 `skills/universal-product-development-guard/templates/AGENTS.md`，将适用内容合并到项目根目录的 `AGENTS.md`。不要覆盖已有规则，也不要把所有项目专属规则照搬到无关项目。

## 3. 先盘点，不急于建立新文案基线

```bash
python .agents/skills/universal-product-development-guard/scripts/ui_copy_gate.py scan --files src --output ui-copy-candidates.json
```

人工审查候选项，区分按钮、字段、状态、必要风险提示、可访问性名称和说明性段落。候选扫描结果不是自动批准的文案清单。

## 4. 建立项目变更范围

复制 `templates/change-scope.example.json`，填写允许修改、禁止修改和必要依赖。先用一个小任务验证门禁，再接入完整CI。

## 5. 运行检查

```bash
python .agents/skills/universal-product-development-guard/scripts/change_scope_gate.py --base origin/main --scope .product-assets/change-scope.json
python -m unittest discover -s .agents/skills/universal-product-development-guard/tests -v
```

## 6. 启用持续门禁

复制 `templates/ci/upem-quality-gates.yml` 到项目 `.github/workflows/` 并按仓库路径调整。配置 CODEOWNERS 和分支保护后，才可以要求新增文案及规则变更必须经过真实负责人审核。

## 更新

重新从 UPEM 仓库获取更新后，先查看 CHANGELOG，再使用安装脚本的 `--replace` 更新已安装副本。替换前确认本地是否有自定义改动。
