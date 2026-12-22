# Loon 双机场分流

[项目与订阅总目录](https://github.com/qjw951215-collab/OpenClash-Loon-Rules#项目与订阅总目录) / 整套分流 · Loon

适用于已经有奶昔命名策略组和 ALL_Filter 的 Loon 配置。保留原节点、DNS、策略组图标与筛选器。先备份当前配置。仓库不含机场账户。

## 本地使用

1. 在「配置 → 快速编辑」的 [Proxy Group] 下添加一行 `wallet = select,ALL_Filter`。已有 wallet 时不要重复添加。
2. 用 [Loon-Rule.txt](Loon-Rule.txt) 替换原 [Rule] 段，包括标题，截止到下一个方括号标题之前。保留其他段。先停用覆盖同类服务的旧规则，避免重复。
3. 保存，开启规则模式。在策略页分别为 AI 和 wallet 选择节点。普通 Apple 服务需要直连时，将 Apple 组选为直连，另将本地 push.apple.com 的策略改为 DIRECT。所有钱包共享同一出口。
4. 打开连接记录，检查 guzzoni.apple.com、mask-api.icloud.com 和 chatgpt.com 命中 AI，kraken.com、bybit.com 和 bitkeep.io 命中 wallet。核对实际出口。

## 远程使用

与本地方案二选一。仅在 qjw951215-collab/Loon-Rules 的 main 分支已公开并可下载 rules 目录后使用。其他仓库请修改 build.py 的地址再生成。添加同一 wallet 组，按 [Remote.txt](Remote.txt) 分别设置 [Rule] 兜底和 [Remote Rule]。请保留无关的自定义条目，移除旧版本地整合规则。不要重复添加段标题。更新订阅后检查全部 30 份列表。文件按顺序拆分，同一策略可能出现多次。规则来源优先级见 [Loon 文档](https://nsloon.app/docs/Rule/)。

普通 Apple 服务及推送直连时，仅把 03-Proxies 和 04-Apple 的 policy 设为 DIRECT，保留 01-AI 在前及 27-Proxies 原策略。04-Apple 另含 [Apple 网络清单](https://support.apple.com/en-us/101555) 中的税务验证、教育上传、管理图标和三个 DigiCert 证书验证域名。第三方域名规则也会影响其他应用对这些主机的访问。

## TikTok 分流

复用原有的 `Tiktok` 策略组。远程配置请将 [26-Tiktok](rules/26-Tiktok.list) 放在 25-Microsoft 前面，避免 Microsoft 的 edgesuite.net 规则先匹配 TikTok 视频域名。已有订阅请手动调整顺序并更新列表。本地配置重新导入 [Rule] 段即可。

每日同步 [TikTok.srmodule](https://github.com/qjw951215-collab/shadowrocket-tiktok/blob/main/TikTok.srmodule) 的域名规则，合并基础列表并去重。出口由 Loon 的 `Tiktok` 组选择。

## 来源与匹配顺序

- [Shadowrocket-AI](https://github.com/qjw951215-collab/Shadowrocket-AI/tree/8a762e276b63aaef06ce6ec98130d06ed64628b3)
- [stable-wallet-rules](https://github.com/qjw951215-collab/stable-wallet-rules/tree/20e86867c31fc78bc2c6a930074610aed119a27c)
- [Shadowrocket-Stash-AdBlock](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock/tree/42227286cf0676514c30c2345b3e4edcd4bfa7cd)
- [Shadowrocket-CN](https://github.com/qjw951215-collab/Shadowrocket-CN/tree/af60366d0e7617383807c42230b46645bb3dde42)

- 基础文件 source/base.txt 为用户提供的去除奶昔 Apple 规则版。原有 28 条进程注释保留在源文件。未恢复奶昔 Apple 规则。普通 Apple 的 23 条来自 Shadowrocket-AI，先匹配 35 条 Siri 和 OpenAI 例外及单独保留的 Apple 推送规则。
- 钱包 26 条优先于 Crypto。广告域名优先于国内直连。国内直连的 cn 后缀可能先于基础域名规则命中。国内 IP 的 no-resolve 规则放在原 GEOIP 之前。其余沿用奶昔顺序，最后走 ✈️Final。
- 以规则类型、匹配值及附加参数为键，首次出现优先。duplicates.tsv 记录忽略项与保留项。基础文件中其余规则可随时恢复。
- 可选 Optional-Ads.plugin 将上游 6 条接口拒绝改为返回空 JSON 字典，涉及知乎、微博、淘宝、闲鱼、百度地图。仅在了解 HTTPS 解密影响后单独使用，需复写和对应四个主机的 MitM。默认整合不解密 HTTPS。
- [自动同步](https://github.com/qjw951215-collab/Loon-Rules/actions/workflows/sync.yml) 每天北京时间 06:37 计划运行，也可手动运行。钱包读取 stash 分支，其他四个源读取 main。上方版本和数量为初始快照。保留 source/base.txt，校验失败或 Remote.txt 变化时停止发布，保留上一版。已导入的列表地址不变，客户端需更新远程规则。保留 notices 内的来源及许可文件。发布前确认有权分发基础规则。
