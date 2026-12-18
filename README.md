# 🍱 UpdateBento

只读升级预警 / Read-only release impact hints for OpenClash and Mihomo.

## 🚀 快速开始 / Quick start

需要 Python 3.9+，无需安装第三方 Python 包。Python 3.9+, standard library only.

    python3 updatebento.py mihomo --installed v1.19.20 --config examples/mihomo.yaml
    python3 updatebento.py openclash --installed v0.46.00
    python3 updatebento.py mihomo --installed v1.19.20 --config examples/mihomo.yaml --fixture examples/release.json
    python3 -m unittest -v

前两项访问固定上游的 GitHub Releases API，第三项使用合成示例，完全离线。可选 YAML 仅读取本地键名；不上传、输出或修改配置，不请求 API 密钥，不下载或运行升级包。

The first two commands fetch the latest stable release from a fixed upstream GitHub repository. The third only uses a synthetic fixture. The optional YAML is scanned locally for key names; nothing is uploaded or modified. The CLI returns JSON with a numeric version comparison and conservative review hints, not an upgrade or a compatibility verdict.

## ⚠️ 局限 / Boundaries

仅看最新稳定版说明，不汇总跳版本时的中间变更。关键词会漏报或误报；没有提示不等于安全。升级前仍应阅读官方说明、备份并在测试环境验证。Limited to the latest release, not a cumulative migration report. Review official notes and test a backup before upgrading. Unknown installed tags are not treated as stale, and non-stable upstream responses fail closed.

Exit 0: valid report; 1: unreadable/unverified input; 2: usage error.
