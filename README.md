# 🍱 UpdateBento

只读查看 OpenClash 与 Mihomo 的最新稳定版，按本机版本和可选配置给出升级前检查提示。Read-only upgrade hints for OpenClash and Mihomo.

## 📦 安装 / Setup

需要 Git 和 Python 3.9+。无需 pip、GitHub 登录或 API token。/ Requires Git and Python 3.9+; no pip dependencies or credentials.

```sh
git clone https://github.com/BuBuXSY/UpdateBento.git
cd UpdateBento
```

以下命令均在仓库根目录运行。在 Windows 上，可将 `python3` 替换为 `py -3`。/ Run the following commands from the checkout; use `py -3` if that is your Windows Python launcher.

## 🚀 先离线试用 / Offline quick start

```sh
python3 updatebento.py mihomo --installed v1.19.20 \
  --config examples/mihomo.yaml --fixture examples/release.json
```

示例返回 `latest: "v1.19.35"`、`status: "update_available"`，提示 DNS 和规则检查。版本和说明来自合成示例，不是实时发布信息。/ The synthetic fixture reports v1.19.35 with DNS and rules hints; it makes no network request.

## 🔔 对比上次报告 / Compare two reports

```sh
baseline="$(mktemp)"
python3 updatebento.py mihomo --installed v1.19.20 \
  --config examples/mihomo.yaml --fixture examples/release.json > "$baseline" &&
python3 updatebento.py mihomo --installed v1.19.20 \
  --config examples/mihomo.yaml --fixture examples/release.json --baseline "$baseline"
```

这段对比示例需要 POSIX shell（例如 Git Bash）。上面两次使用同一份输入，因此 `comparison.changed` 和 `comparison.newer_release` 都是 `false`。正式使用时保存成功生成的 JSON；下一次针对同一上游传入 `--baseline`。不要把新报告直接重定向到正在读取的基线文件。

The baseline must be a JSON report from the same upstream. `newer_release` means the latest numeric version increased; `upstream_version_decreased` means it went down. `changed` can also reflect a different installed version or a change in review hints, not a new upstream release. With a scheduler, replace the baseline only after a successful fetch.

## 🌐 查真实发布 / Check a live release

```sh
python3 updatebento.py openclash --installed v0.46.00
python3 updatebento.py mihomo --installed v1.19.20
```

把示例版本换成你实际安装的版本。可加 `--config /path/to/config.yaml` 缩小检查范围。本地配置仅用于匹配键名，不上传、不输出配置值、不执行发布说明或安装更新。联网查询固定请求公开 GitHub Releases API。

Replace sample installed versions with yours. The optional YAML is read locally for key names only. It is not uploaded or modified. The live check retrieves release metadata; it never downloads or runs update packages.

| status | 含义 / Meaning |
| --- | --- |
| update_available | 最新版本比已装版本高 / Latest numeric version is higher |
| up_to_date | 数字版本相同 / Same numeric version |
| ahead | 已装版本比最新稳定版高 / Installed numeric version is higher |
| unknown | 无法可靠识别已装版本 / Installed version could not be parsed |

退出码：0 表示报告有效（不代表无需升级）；1 表示请求、文件或报告校验失败；2 表示 CLI 用法错误。/ Exit codes: 0 valid report, 1 request or validation failure, 2 usage error.

## ⚠️ 范围与限制 / Scope and limits

仅检查最新稳定版，跳版本升级应另看中间发布说明。关键词只能提示可能相关的配置项，会漏报或误报；没有提示不等于兼容。升级前读官方说明、备份并在测试环境验证。/ Hints are keyword-based, not a compatibility verdict or a cumulative migration guide.

官方发布 / Upstream releases: [OpenClash](https://github.com/vernesong/OpenClash/releases) · [Mihomo](https://github.com/MetaCubeX/mihomo/releases).

## 🧪 运行测试 / Run tests

```sh
python3 -m unittest -v
```

测试只用本地示例，不需要网络。/ The suite uses local fixtures only.
