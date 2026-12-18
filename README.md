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

## 🔔 对比上次结果 / Compare against a prior report

    python3 updatebento.py mihomo --installed v1.19.20 --config examples/mihomo.yaml --fixture examples/release.json > previous.json
    python3 updatebento.py mihomo --installed v1.19.20 --config examples/mihomo.yaml --baseline previous.json

用上一份同一上游的 JSON 报告做基线。只有指定基线才会添加 comparison。可在定时任务里用 comparison.newer_release 筛选新稳定版，用 comparison.changed 检查整体变化；配置键变化可能来自本机配置，并不证明上游有兼容性问题。建议使用相同配置输入比对，并在成功获取报告后才轮换基线。

Pass a previously saved report for the same upstream to add comparison, including new-release, upstream version decrease, and review hint changes. This command does not save or overwrite a state file itself. In a scheduler, only rotate a baseline after a successful fetch. All remarks about keyword evidence still apply.
