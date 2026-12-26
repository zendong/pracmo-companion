# 甲程行动 JSON 合同

Skill 保存本类型的新私有练法时，按[投稿预填资料](../publication-metadata.md)补齐 `publicationMetadata` 的适合谁、分类及标签；封面可选。

顶层只允许 `schemaVersion`、`clientRequestId`、`action`，有模型时另加 `modelReceipts`。版本固定为 `pracmo-track-action@v1`。

`clientRequestId` 长 8–64，只使用字母、数字、点、下划线、短横线，首字符为字母或数字。同一内容重试保持不变。

行动通用必填：`title`、`scheduleType`、`timezone`、`startDate`、`deadlineLocalTime`、`completionMode`。`scheduleType` 为 `daily / weekdays / weekly_quota / once`；日期为 `YYYY-MM-DD`，本地截止时间为 `HH:mm`。

内容模式：`self_directed` 不带生成配置或跟练计划；`puki_generated` 带 `generatedContentConfig`；`follow_along` 带 `followPlan`。`timezone` 使用用户确认的 IANA 时区，例如 `Asia/Shanghai`。标题 1–100 个字符，说明最多 500 个字符。

| `contentMode` | `completionMode` | 需要的内容 |
| --- | --- | --- |
| `self_directed` | `one_tap` 直接打卡、`text` 文字记录、`rich_media` 图文记录 | 省略生成配置和跟练计划 |
| `puki_generated` | `one_tap` | 只附 `generatedContentConfig` |
| `follow_along` | `one_tap` | 只附 `followPlan`。完成最后一阶后，`afterCompletionPolicy` 取 `continue_last_level` 继续最后一阶或 `end_action` 结束行动 |

## 排期与提醒

| `scheduleType` | `scheduleConfigJson` 的内容 |
| --- | --- |
| `daily` / `once` | 省略。 |
| `weekdays` | 必填 `{"weekdays":[1,2,3,4,5]}`，周一为 1、周日为 7，天数不重复。 |
| `weekly_quota` | 必填 `{"targetCount":1}`，填写本行动每周目标次数（1–7）。 |

`scheduleConfigJson` 和 `reminderConfigJson` 在请求中都是 **JSON 字符串**，如 `"scheduleConfigJson": "{\"weekdays\":[1,2,3,4,5]}"`。可用 `"reminderConfigJson": "{\"defaultBeforeDeadlineMinutes\":60}"` 从截止时间前推一小时，或用 `times` 提供去重后的本地提醒时刻。不设置提醒时省略此字段。`gracePolicy` 可选 `none`、`two_hours`、`next_day_noon`。具体时间取值见[行动工作流](workflow.md#截止时间与提醒硬要求)。

## 小璞生成配置

`contentMode` 为 `puki_generated` 时，`completionMode` 必须为 `one_tap`。在 `generatedContentConfig` 中写整数 `schemaVersion: 1`、`type` 和 `instruction`。轻阅读为 `reading`，快问答为 `quick_qa`。`instruction` 去掉首尾空白后须为 1–1,000 个 Unicode 字符。

快问答可在 `quickQa.questionType` 指定 `auto`、`single_choice`、`multiple_choice`、`true_false`、`short_answer` 或 `mixed`，省略时由服务端用 `auto`。轻阅读省略 `quickQa`。只有实际确认了来源预设时才写 `sourcePresetCode`。

## 可执行例子

从 Skill 根目录执行下面的本地校验。示例覆盖[工作日写作](examples/weekdays-writing.json)、[小璞轻阅读](examples/puki-reading.json)和[小璞快问答](examples/puki-quick-qa.json)，快问答同时演示每周配额排期。另有[两阶跟练](examples/follow-along.json)示例。

```bash
for file in references/action/examples/*.json; do
  pracmocli validate action "$file" --stage finalized || exit 1
done
```

正式创建时，把示例复制到草案目录，按用户的日期、时区、内容与同环境分类改写，使用这个请求专属的 `clientRequestId`。执行[创建和回读](workflow.md#创建)前先运行 `actions add "$TRACK_ID" "$DRAFT_DIR/action.json" --dry-run`。

## 跟练计划和请求边界

`followPlan.levels` 至少有 1 个练阶。Server 按提交时的账号权益校验每份计划的上限，非会员最多 30 阶，有效会员最多 300 阶。若返回 `data.reason=follow_level_count`，以 `data.limit` 为准。`membershipUpgradeHelps` 为 `true` 时，告知用户开通会员后的上限 `membershipLimit`，或请用户确认如何缩减计划。

私人跟练的 3D 模型先按[私人模型](../explore/workflow.md#私人模型)核对授权与登记回执。模型块写在对应练阶的 `contentBlocks` 中。仅填写回执中的版本、1 至 80 字的标题及可选说明，说明最多 500 字。模型不写入图片清单，不得携带密钥或下载地址。在请求顶层附上按版本索引的 `modelReceipts`。禁止私人分享。作者可另行投稿，审核通过后公开。

```json
{"blockType":"model_3d","config":{"assetVersionId":"VERSION_FROM_RECEIPT","_content":{"title":"机械键盘"}}}
```

每个练阶包含 1–20 个 `contentBlocks`。文字 block 使用非空 `textContent`。图片 block 使用 `blockType=image`、非空 `caption` 和 `mediaUrl`。创作阶段 `mediaUrl` 为 `asset://<assetId>`，最终请求必须是带 host 的绝对 HTTPS URL。每份计划最多 30 个 `followPlan.checkpoints`，用从 0 开始的 `levelIndex` 指向练阶，每个练阶最多一个检查点。

图片内部来源和审阅信息保存在独立 `pracmo-action-images@v1` manifest，不发送给 Server。最终 action JSON 禁止 `assetId`、manifest、`asset://`、`file://`、data URL 或本地路径。

不得携带 accountId、trackId、sourceType、sourceRefId、publicActionId、catalog、审核/发布状态、运行态、打卡或守甲数据。Server 从 URL 和 API Key 绑定 owner 与 active 甲程，并固定来源为 `open_api`。
