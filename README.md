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

## 短剧插播

远程配置直接更新已有的 [05-REJECT](rules/05-REJECT.list)，让它排在 06-DIRECT 前面。手动粘贴的本地规则需重新载入 [Loon-Rule.txt](Loon-Rule.txt) 的规则段。两种方式都不需要新增插件或信任证书。

共用清单收录广告视频和广告 SDK 的精确别名。Loon 另外用四条通配规则匹配 `dizgslb.com` 上标有 `-reading-ad` 的视频主机、`ads3-normal-` 和 `ads5-normal-` 开头的字节广告线路，以及穿山甲的两字符线路名。构建时检查广告会被拒绝，并验证正片、封面和设备注册样例未被误拦。广告和正片共用接口、提前缓存的内容及应用内倒计时仍可能出现。依赖激励视频的功能可能受影响。

## 开屏广告补充

Loon 通过原有公共上游 [Shadowrocket-Stash-AdBlock](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock) 同步 [AWAvenue 秋风广告规则](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) 原版全部无条件域名后缀规则，只排除必要的 Siri/GPT、支付、登录和正常内容保护冲突。仍使用原有 [05-REJECT](rules/05-REJECT.list)，不新增订阅或 HTTPS 解密规则。上游保留既有精确广告域名及其他规则；此次原版 1,020 个后缀保留 952 个、排除 68 个，去除既有重复后新增 948 个后缀。数量随上游和必要保护更新变化。Loon 本地规则由同一来源生成。每四小时自动同步、原地址不变；客户端更新后以连接日志核对实际效果。

AWAvenue 来源及 GPLv3 许可见 [notices/AWAvenue.txt](notices/AWAvenue.txt) 和 [notices/GPL-3.0.txt](notices/GPL-3.0.txt)。其规则及衍生部分遵循原许可；本仓库中其他来源的权利与许可不变。

## TikTok 分流

复用原有的 `Tiktok` 策略组。远程配置请将 [26-Tiktok](rules/26-Tiktok.list) 放在 25-Microsoft 前面，避免 Microsoft 的 edgesuite.net 规则先匹配 TikTok 视频域名。已有订阅请手动调整顺序并更新列表。本地配置重新导入 [Rule] 段即可。

每 4 小时同步 [TikTok.srmodule](https://github.com/qjw951215-collab/shadowrocket-tiktok/blob/main/TikTok.srmodule) 的域名规则，合并基础列表并去重。出口由 Loon 的 `Tiktok` 组选择。

## 国内直连补充

[ChinaExtra.list](source/ChinaExtra.list) 是独立维护的域名快照。首次加入 197 个域名，覆盖深圳本地服务、出行、办公、生活消费等。每次构建会重新检查冲突，保留原有 06-DIRECT 地址。更新远程列表时请保留 01-AI、04-Apple 和 05-REJECT 在 06-DIRECT 前。使用本地规则时重新载入 [Loon-Rule.txt](Loon-Rule.txt)。

补充清单只接受具体域名后缀。候选同时见于 MetaCubeX cn 和 Loyalsoldier direct，并通过下列服务清单交叉筛选。排除两份海外清单中出现的域名、共享出口和其他策略占用的域名。来源之间可能共享上游。此次使用的快照如下，后续不会直接导入这些仓库的全部新条目。

| 参考清单 | Git blob 版本 |
| --- | --- |
| [felixonmars / accelerated-domains.china.conf](https://github.com/felixonmars/dnsmasq-china-list/blob/master/accelerated-domains.china.conf) | `89f7a5b626a96625eeb1ea446eb53f831075530a` |
| [MetaCubeX / geolocation-cn.list](https://github.com/MetaCubeX/meta-rules-dat/blob/meta/geo/geosite/geolocation-cn.list) | `7128e2e81fd7756b90d072cf422698ffb844a5fb` |
| [blackmatrix7 / China_Domain.txt](https://github.com/blackmatrix7/ios_rule_script/blob/master/rule/Clash/China/China_Domain.txt) | `4417f333c5483f4788cb51b499d05d36db68fa87` |
| [ACL4SSR / ChinaDomain.list](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/ChinaDomain.list) | `96acf6ff589080dbba161723cd4e0ae5282c101e` |
| [MetaCubeX / cn.list](https://github.com/MetaCubeX/meta-rules-dat/blob/meta/geo/geosite/cn.list) | `d2745f0896ec2d861ffefd9afa1a83d1a4dd1d7f` |
| [Loyalsoldier / direct.txt](https://github.com/Loyalsoldier/surge-rules/blob/release/direct.txt) | `bfaf1c143bd8190b4fb73b86bbfdac6102a38e83` |
| [MetaCubeX / geolocation-!cn.list](https://github.com/MetaCubeX/meta-rules-dat/blob/meta/geo/geosite/geolocation-!cn.list) | `79419978d07cc592a48e30d01d3e493290b088d5` |
| [Loyalsoldier / proxy.txt](https://github.com/Loyalsoldier/surge-rules/blob/release/proxy.txt) | `a95ee94674b40e0c341e15150b0e63c1dfda1a43` |

构建会跳过与专用规则冲突的补充域名，并检查两组 AI 域名和 Siri、ChatGPT 代表主机的首条匹配。AI 检查失败时停止发布。仅验证规则匹配，设备上的 DNS、插件、节点和系统服务仍需以连接记录为准。

## 来源与匹配顺序

- [Shadowrocket-AI](https://github.com/qjw951215-collab/Shadowrocket-AI/tree/8a762e276b63aaef06ce6ec98130d06ed64628b3)
- [stable-wallet-rules](https://github.com/qjw951215-collab/stable-wallet-rules/tree/20e86867c31fc78bc2c6a930074610aed119a27c)
- [Shadowrocket-Stash-AdBlock](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock/tree/42227286cf0676514c30c2345b3e4edcd4bfa7cd)
- [Shadowrocket-CN](https://github.com/qjw951215-collab/Shadowrocket-CN/tree/af60366d0e7617383807c42230b46645bb3dde42)

- 基础文件 source/base.txt 为用户提供的去除奶昔 Apple 规则版。原有 28 条进程注释保留在源文件。未恢复奶昔 Apple 规则。普通 Apple 的 23 条来自 Shadowrocket-AI，先匹配 35 条 Siri 和 OpenAI 例外及单独保留的 Apple 推送规则。
- 钱包 26 条优先于 Crypto。广告域名优先于国内直连。国内直连的 cn 后缀可能先于基础域名规则命中。国内 IP 的 no-resolve 规则放在原 GEOIP 之前。其余沿用奶昔顺序，最后走 ✈️Final。
- 以规则类型、匹配值及附加参数为键，首次出现优先。duplicates.tsv 记录忽略项与保留项。基础文件中其余规则可随时恢复。
- 可选 Optional-Ads.plugin 将上游 6 条接口拒绝改为返回空 JSON 字典，涉及知乎、微博、淘宝、闲鱼、百度地图。仅在了解 HTTPS 解密影响后单独使用，需复写和对应四个主机的 MitM。默认整合不解密 HTTPS。
- [自动同步](https://github.com/qjw951215-collab/Loon-Rules/actions/workflows/sync.yml) 每 4 小时检查一次上游，计划于北京时间 01:53、05:53、09:53、13:53、17:53、21:53 运行，也可手动运行。钱包读取 stash 分支，其他四个源读取 main。上方版本和数量为初始快照。保留 source/base.txt，校验失败或 Remote.txt 变化时停止发布，保留上一版。已导入的列表地址不变，客户端需更新远程规则。保留 notices 内的来源及许可文件。发布前确认有权分发基础规则。

## 支持项目 / Support this project

如果这个项目为你节省了时间、解决了实际问题，欢迎自愿请维护者喝杯咖啡，支持项目后续工作，包括上游规则同步、规则校验与 Loon 兼容性核对。每一份鼓励都能让持续维护多一份动力。

| 支付宝 | 微信支付 |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg" alt="支付宝自愿赞赏二维码" width="180"></a> | <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg" alt="微信自愿赞赏二维码" width="180"></a> |
| [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg) | [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg) |

**赞赏完全自愿。** 本仓库现有免费功能和使用方式保持不变，是否赞赏不影响下载、订阅或更新，也不承诺额外服务。感谢每一位使用、反馈和支持此项目的朋友！

欢迎 Star 或通过 [Issues](https://github.com/qjw951215-collab/Loon-Rules/issues) 提交问题；请不要附上账号、密码或私有订阅地址。
