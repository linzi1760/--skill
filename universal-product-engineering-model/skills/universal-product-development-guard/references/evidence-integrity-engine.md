# 证据完整性与发布引擎

## 目的

区分“清单写了通过”和“证据文件确实存在”。发布门禁必须验证本地证据路径、交付产物和 SHA-256；外部链接只记录为待外部核验，不宣称已经读取或验证其内容。

## 使用方式

先运行原有结构门禁：

```bash
python scripts/release_evidence_gate.py --manifest .product-assets/release-evidence.json
```

再验证本地证据和产物：

```bash
python scripts/verify_release_evidence.py --manifest .product-assets/release-evidence.json --root .
```

正式发布声明需要在清单中增加 `artifact_path`，并确保 `artifact_sha256` 与实际文件一致。`passed` 检查的本地 `evidence` 文件必须存在；URL 会被标记为外部引用，不会由该脚本自动抓取。

## 不能替代的工作

- 文件存在不证明内容真实或测试设计正确。
- CI 通过不证明真实设备、生产环境或商业效果。
- 浏览器截图不证明所有交互路径正常。
- 发布产物哈希一致不证明部署服务正在运行该产物。

因此，发布报告仍需说明测试对象、Commit、环境、步骤、预期、实际结果、限制和未验证范围。
