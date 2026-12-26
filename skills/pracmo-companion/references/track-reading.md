# 授权与甲程读取

本包面向练成国内账号，使用 `--env prod` 和 API 地址 `https://apis.pracmo.com/open/v1`。最低 CLI 版本为 0.1.19。该版本支持清单样式、使用方式、分组与视频校验，也支持私人 3D 模型登记和收录时转存来源封面，本地预检支持超过 30 项的清单和超过 20 阶的跟练。跟练的实际账号额度由服务端校验。使用官方 npm registry 安装，安装后核对 `pracmocli version`。

```bash
npm install -g @pracmo/pracmo-cli --registry=https://registry.npmjs.org/
pracmocli version
```

更新后版本仍低于要求、无法确认版本或输出为 `dev` 时，只做与版本无关的备稿，说明缺少的版本，不循环安装。执行前可用 `pracmocli help` 核对命令。CLI 已识别命令但服务端尚未提供对应能力时，记录实际响应，继续可验证的只读查询与草案准备。

## 宿主授权

优先用宿主已配置的 `PRACMO_AGENT_ID`。未配置时用当前宿主的官方标识，例如 Codex 使用 `codex`。最长 48 位，首位小写英文字母，其余为小写字母、数字或分隔单词的单个短横线。不要用账号、会话 ID 或随机值。每次执行命令前确保 `AGENT_ID` 实际有值，独立执行的 shell 可能不保留上次赋值。

先执行 `auth status`。即使退出码非零，也先读取标准输出中的 `status`。

| 状态 | 下一步 |
| --- | --- |
| `logged in` 且 `authenticated` 为 true | 继续读甲程。 |
| `none`、`expired`、`revoked` | 发起一次登录，把授权链接交给用户。用户确认后用同一标识再查状态。 |
| `pending` | 沿用已有链接，等待用户确认，不重复登录。 |
| `invalid` | 核对宿主标识与凭证来源。宿主注入的失效凭证须在宿主中更新，文件凭证可重新授权。 |
| `unavailable`、无法解析 | 暂停联网步骤，检查连接和本地配置，恢复后重查状态。不要据此要求重新授权。 |

仅在需要新授权时执行以下命令。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" auth login
```

使用手动集成时，用户可在 `https://www.pracmo.com/app/agents/<agent-id>/api-key` 登录、生成并查看 Key，由宿主的安全配置注入 `PRACMO_AGENT_API_KEY`。一对凭证与标识一起配置。对话、草案、命令参数与日志均不得包含 Key。
对联网命令始终显式使用 `--env prod` 并固定 `--base https://apis.pracmo.com/open/v1`，不让本地环境变量更换目的地。遇到凭证错误可用下列自检核对 `baseUrl`，已撤销的 Key 需重新授权。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" doctor
```

## 命令与参数表

从本次响应的 `data` 或本地文件取值。示例中的变量先赋值，命令里保留双引号。可选参数没有值时连同选项一起省略。不要把示例名称、占位文本或空串当成 ID。

| 变量 | 取值和用途 |
| --- | --- |
| `TRACK_ID` | `tracks list` 返回的 `tracks[].trackId`，用 `tracks get` 确认。已有真实 ID 可直接查详情。 |
| `DRAFT_DIR` | 当前一项内容的本地目录。创建容器和写入成员分开存放。 |
| `CLIENT_REQUEST_ID`、`COLLECTION_REQUEST_ID` | 分别取成员或独立练法、所属容器的原 JSON 顶层 `clientRequestId`。新请求各生成一个，8–64 位 ASCII 字母、数字、点、短横线或下划线，首位为字母或数字。可使用本地 UUID。 |
| `COLLECTION_ID` | 从对应集合列表或创建响应取 `collectionId`。见闻集用 `explore-collections`，练习册用 `collections`，两者不可混用。 |
| `ACTION_ID`、`CHECKLIST_ID`、`EXPLORE_ID`、`EXERCISE_ID` | 取创建或成功回执里的 `actionId`、`checklistId`、`exploreId`、`exerciseId`。读取前三类详情需先传甲程 ID，`exercises get` 和 `exercises questions` 只传练习 ID。 |
| `KIND`、`SOURCE_ID` | 投稿资料按[对象类型表](publication-metadata.md#更新已有对象)成对取值。目录查询 `tracks content --kind` 用下方另一组取值。 |
| `KEYWORD`、`NEXT_CURSOR` | 关键词取用户目标或标题。游标从上一页的 `nextCursor` 原样取得，首页省略，空值结束，重复游标停止并记录未读完。 |

## 甲程、目的地与阶段

`tracks list` 默认查 active 甲程，关键词是位置参数。按 `pageNum` 从 1 递增，每页 1–100 条，默认 100 条。已读数量达到 `total` 或返回空页就停止。需要阶段或进度时才运行 `tracks context`，`--days` 为 1–90 的整数，默认 14。


- 按关键词缩小范围，按响应的分页信息继续读取。读取成功且只有一个明确匹配时使用它，在保存前告知用户甲程名称。存在多个合理候选时列出名称和可区分的目标摘要供用户选择，内部保留对应 ID。没有可用的 active 甲程时提示先在手机端创建或选择甲程。
- 用户直接给出 ID 时用当前凭证读取详情。写入路径要求 active 甲程，练习还需要按模块规则核验练习册。基础读取失败、归属不符或容器消失时停在该项并复核。
- 本次确定的甲程 ID 写作 `TRACK_ID`。每项内容的本地产物目录写作 `DRAFT_DIR`。替换示例变量后再运行相关命令。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks list "$KEYWORD" --page 1 --page-size 20
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks context "$TRACK_ID" --days 14
```

上下文的 `quality` 标出各分区的可用性。已完成练习事件可用作完成事实，推断掌握水平时仍需具体作答证据。缺少手机端回写的数据保持未知。返回的 `basis.goalPathFingerprint` 作为本次建议的阶段依据，在相关内容提交前应复读并重新核对。

- `path.currentState` 是已确认的位置，`path.focusState` 是下一关注阶段，`path.targetState` 是目标。只有 `evaluations.accepted` 中的阶段评估已定稿。`pendingConfirmationCount` 只用来说明待确认数量。具体标准缺少充分证据时保留不确定性。
- `progress.metrics` 按 `progress.days` 和 UTC `progress.asOf` 统计已记录的练习完成、行动期完成和清单核对完成。只有 `quality.progressMetrics=ready` 才可以报告计数；0 表示观察窗口内没有相应服务端记录。历史无可靠归属的活动可能不在统计内。近期条目有 `eventId`、`targetId` 和 `origin`，可核验的服务端事实来自 `live` 或 `backfill`。
- 涉及阶段的提交缺少 `basis`，或接口提示上下文已变化时，重新读取后核对建议依据，再决定是否提交。

## 按类型查已有内容

按当前计划需要查询相应类型，`--kind` 接受 `explore`、`exercise`、`action`、`checklist`、`material`。可按标题筛选。目录和见闻列表的 `--limit` 为 1–100，见闻的 `practices` 为 1–50，都默认 20。响应有 `nextCursor` 时保持原条件并追加 `--cursor "$NEXT_CURSOR"`。以返回的 `objectId` 和实际 `containerId` 核对对象，接下来用对应详情回读。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks content "$TRACK_ID" --kind explore --keyword "$KEYWORD" --limit 20
```

资料结果只包括当前账号所有且与该甲程相关的对象。目录中的 `currentRevisionId` 表示当前版本。需要回看见闻引用的原文时，以见闻详情中的固定 `revisionId` 读取。目录中的匹配结果用于寻找候选和去重。阅读、完成或掌握情况由各自的实际记录确认。

练习目录的 `status` 表示内容生成状态。查看 `playStateQuality` 后使用 `playStatus`。只有 `ready` 时可解读待开始、进行中和已完成。进行中的记录用 `ongoingRecordId` [查询真实作答位置](exercise/read-back-and-migration.md#回读实际作答)。`unavailable` 或字段缺失时，仍可用目录查找练习，作答状态保留未知。
