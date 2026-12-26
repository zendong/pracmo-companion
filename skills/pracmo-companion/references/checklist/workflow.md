# 清单

在用户选定的存量甲程中创建清单内容。内容创建后归用户所有，后续如需公开可在公开内容流程中继续推进；这个 skill 不创建甲程，也不含公开清单投稿/审核操作。

开始前完整阅读 [checklist-json-contract.md](checklist-json-contract.md)。涉及图片、事实性物品位置/证照样式/步骤说明或安全相关内容时，再完整阅读 [checklist-image-grounding-and-review.md](checklist-image-grounding-and-review.md)。

## 确认目的地

按[授权与甲程读取](../track-reading.md)确认账号、Agent 标识及 active 甲程。本次会话中已验证的归属可供多个模块共用，实际创建前复核。

## 设计清单

先明确勾选一项代表什么，例如已核实、已看完或已到访。用户要在练成里逐项完成的片单、路线和步骤可创建为私人清单。只需集中阅读资料时按需选择见闻集。沿用现有甲程，创建后可直接开始核对。

### 选择样式与使用方式

优先采用用户指定的样式。未指定时按条目顺序的含义选择。

| 用户想做什么 | `checklist.layout` | 怎么写 |
| --- | --- | --- |
| 出发核对、图文说明、纯文字清单 | `illustrated` 图文，默认 | 没有媒体就只显示标题。有媒体时按 block 顺序预览首个可展示的图片或嵌入视频，详情保留完整内容。 |
| 按偏好、优先级或明确名次看电影、读书 | `ranked` 榜单 | 标题用片名或书名，把推荐理由放进正文。尊重用户提供的次序，推荐排序注明依据，不虚构公认排名。 |
| 游记站点、参观动线、按顺序完成步骤 | `route` 路线 | 每项写一个地点或可完成的步骤，按实际先后排列。不同天或阶段可分组。 |

使用方式独立选择。一次行程、只需完成一轮的片单用 `usageMode: "once"`。每次出门或反复执行同一流程用 `usageMode: "repeatable"`。意图未指定且没有复用信号时和 App 手工新建一致，显式写 `once`。不发送简约、画廊、步骤或日程等其他样式。清单不安排提醒。

- 标题在全清单内唯一，最多 255 个字符。不要在标题写序号、方框或必核星号。必核项用 `isRequired: true`，由 App 展示标记。
- 单层分组直接写在连续条目的 `groupTitle` 和 `groupOrder` 上。条目按整单顺序排列，`sortOrder` 可全部省略，或按 1000、2000、3000 递增，跨组不重置。分组不占名次。
- 核对表用结果判断句，保留重要检查点。片单、路线可以直接用作品名、地点或步骤名。通过 `scene`、`whenToUse` 或 `description` 说明使用时机、勾选含义或排序依据。
- 遵循[字段与示例](checklist-json-contract.md)。用户未提供或未授权使用图片时，可保留纯标题和说明。视频须核实作品与分 P，不能播放的来源改用已核实的原站链接。
- 不要生成账号、甲程归属、来源、模板标记、分享、投稿、审核状态、运行记录或任何打卡数据。

以下无图样例仅演示结构。正式保存前按主流程预填投稿资料，并生成本次请求 ID。

```json
{
  "schemaVersion": "pracmo-track-checklist@v1",
  "clientRequestId": "checklist-20260925-flight-prep",
  "checklist": {
    "title": "带父母第一次坐飞机",
    "layout": "illustrated",
    "usageMode": "once",
    "scene": "出发前",
    "whenToUse": "出门前一晚与到机场前",
    "description": "防住证件、行李与值机相关的关键遗漏",
    "items": [
      {
        "title": "证件与登机牌已放进随身包",
        "isRequired": true,
        "blocks": [{ "blockType": "text", "payload": { "text": "不要放进托运行李" } }]
      },
      { "title": "充电宝已放进随身行李" },
      { "title": "已确认值机柜台与登机口" }
    ]
  }
}
```

## 内容产出与依据（硬要求）

本节与设计清单、图片门禁同级：任何一条不满足，都不得交付，也不得创建。

- **每条都要能当场打钩**：用户看完能明确说"这条我确认了"或"这条还没做"。核对标准含糊时补充说明，例如在片单说明中写明看完一部勾选一项。
- 核对表优先写结果。路线可以写有先后关系的具体步骤，长说明放入条目详情。
- **判断标准写进 block**：当一条判断句需要说明"怎样才算做到了"，用该项的 `text` block 写清判断口径（例如"充电宝额定能量不超过 100Wh"），不要把标准塞进标题。
- [用户指定材料模式](../../SKILL.md#先分清内容依据)下，以下外部资料规则仅在用户明确要求补充或核验时启用；材料不足不自动上网。
- **事实性内容必须有依据**：数字、限量、时限、机构规定、证照要求、专业关系必须来自用户材料或**实际打开过的可靠资料**。优先官方规定、正式标准、承运方/主办方一手说明；不得依赖模型参数记忆。搜索摘要只能定位资料，不能作为唯一证据。无法确认时删去该断言、降低为非事实表达，或向用户索取资料。
- 可重复清单避免写入会很快过期的价格、促销、临时政策。确需写入时效性内容时，以实际打开的一手页面为准并写清核对日期。
- **分场景不重叠**：同一张清单里不要出现两条互相蕴含或互相矛盾的条目（例如"护照在包里"与"证件都带齐"）。服务端体检会把这类问题标为重复或矛盾。
- **安全边界具体**：健康、用药、出行安全类内容只给一般性核对项与提醒，不做个体化建议，不承诺结果；涉及就医、用药、法律等专业判断时，清单只提示"是否已咨询专业人士"，不代替专业结论。

## 图片创作包

可用经授权的海报辨认作品、实景图辨认站点、对照图说明步骤或物品位置。海报须核对片名和版本，实景图须匹配地点。不要用生成画面冒充真实海报或现场照片。

图片使用有权使用的原图或真实场景生成图。生成图的整张完整成图必须由图片生成工具直接产出，默认禁止本地排版：不得用 Pillow、Canvas、SVG、HTML/CSS、截图拼贴、后期贴字、透视合成或代码绘图把物品、文字、数字、箭头或背景排到图上。只允许不改变可见内容的压缩、格式转换、元数据清理和透明通道处理。出现错字、错数字、错误物品、误导性位置或不真实时，整图重新生成；只有用户明确要求本地排版或合成时才可例外并记录。

图片生成连续失败或长时间无进展时停止重试（同一图不得超过 3 次尝试），向用户报告进展并给出选项：更换来源模式、调整场景描述、或稍后重试。

用两个文件创作：

- `checklist.authoring.json`：保持最终 API 结构，image block 的 `payload.url` 临时使用 `asset://<assetId>`。
- `checklist-images.json`：使用 `pracmo-checklist-images@v1`，记录来源、事实、精确文字/数字、物品关系、block 位置、许可和审阅。

```json
{
  "blockType": "image",
  "payload": {
    "url": "asset://baggage-tag",
    "caption": "行李牌应挂在提手处"
  }
}
```

先压缩到独立审阅目录：

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images compress \
  --manifest "$DRAFT_DIR"/checklist-images.json \
  -o "$DRAFT_DIR"/reviewed/checklist-images.json \
  "$DRAFT_DIR"/checklist.authoring.json
```

压缩会清除旧 `review`。必须打开 `reviewed/assets/` 中的实际文件重新检查，并把实际 SHA-256 写入 `review.reviewedSha256`。

## 图片与一致性硬门禁

逐图与来源、caption、清单项标题、判断标准 block 比较：

1. 逐字核对图片文字、标签、符号、数字、单位、限量与时限。
2. 核对物品位置、朝向、接口方向、颜色特征与先后顺序，不得镜像或反转造成误导。
3. 图片与该项的 caption、作品、站点或核对标准必须一致，不得给未列为清单项的结论配图。
4. 核对安全提示、禁忌与风险说明；不得把需要专业确认的事项表现为可自行判定。
5. 检查裁切、高亮或箭头是否造成误导，手机端缩放后是否仍清楚。
6. 来源与许可完整；事实图中的 claims、数值和关系均可追溯。

OCR 和视觉模型只能辅助，不能代替逐项比较。任何不确定、来源冲突、物品歧义或安全问题都必须先修正并重新审阅。🛑 任何一项未通过都不得创建。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images validate \
  --stage reviewed \
  --type checklist \
  --manifest "$DRAFT_DIR"/reviewed/checklist-images.json \
  "$DRAFT_DIR"/checklist.authoring.json
```

## 图片上传与最终化

执行[配图上传与回读](../image-storage.md)。新配图须来自本次练成 OSS 最终化回执。即使第三方图片是有效 HTTPS 且能通过结构校验，也不能直接提交。仅备稿时停在本地，缺授权或缺回执时不提交。

reviewed 校验通过后运行：

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images finalize \
  --manifest "$DRAFT_DIR"/reviewed/checklist-images.json \
  --type checklist \
  -o "$DRAFT_DIR"/checklist.json \
  "$DRAFT_DIR"/checklist.authoring.json

pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images validate --stage finalized --type checklist "$DRAFT_DIR"/checklist.json
```

最终化使用 `clientRequestId + assetId + reviewedSha256` 构造确定性键，上传到本人 `practiceAssets` 前缀，重新下载比较哈希，再把 `asset://` 替换为 HTTPS `payload.url`。CLI 内置全部能力，无需 Python/Pillow/oss2 依赖，不得绕过最终化命令。

无 image block 的清单跳过压缩、审阅与最终化：直接写 `output/<slug>/checklist.json`（不经过 `checklist.authoring.json`），用同一命令校验通过后即可创建：

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images validate --stage finalized --type checklist "$DRAFT_DIR"/checklist.json
```

创建失败或超时后重用同一份 `checklist.json`；不要重新最终化、改变 URL 或请求 ID。`checklist-images.finalized.json` 是续传台账，不得发送给清单 API。

普通清单条目图片用原回执 URL，从私有清单进入公开快照及导入副本时均保留原路径。不要替换 `material/` 前缀，不要将条目图当成投稿封面或加签私有文件。提交前按创作稿的条目与块位置核对每张图。创建后按同一位置比对读回的 `payload.url`，不同就记录差异，不重复创建。

## 创建

在实际创建前对最终文件执行本地预检。预检通过仅表示结构有效，不代表已经创建或回读。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" checklists add "$TRACK_ID" "$DRAFT_DIR"/checklist.json --dry-run
```

🛑 创建前逐项确认：目标甲程来自本次会话刚读取的 active 列表、所有适用门禁已通过、用户已授权实际创建——任一不满足立即停止，不创建。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" checklists add "$TRACK_ID" "$DRAFT_DIR"/checklist.json
```

这会调用 `POST /open/v1/learning-tracks/:trackId/checklists`。`trackId` 必须来自当前 API Key 刚读取到的 active 甲程。创建的清单是**可核对**的清单内容，用户可在练成 App「甲程详情 → 清单」里直接开始核对。本 skill 不含公开清单投稿/审核操作。

## 幂等与反馈

- 同一内容重试保持相同 `clientRequestId` 和最终 JSON。响应 `created=false` 表示重放，使用原清单 ID。异载荷冲突时核对实际对象和原请求。
- 🛑 用户只要求草稿时保存/展示草稿并停止，不上传、不调用创建接口。
- 创建成功后用清单标题和[打开已保存的对象](../read-back-and-recovery.md#打开已保存的对象)中的 Markdown 链接交接。需要手动入口时给出「练成 App → 甲程详情 → 清单」。用户在详情页可开始核对。
- 甲程不存在、已结束或不属于当前用户时停止；不要自动改投其他甲程。

## 红线（绝不做）

- 创建甲程，或调用任何甲程创建/导入接口。
- 创建清单模板、公开投稿，或调用分享/审核/导入接口。
- 擅自安排日程、提醒，或写入无法判断是否完成的条目。
- 用模型参数记忆、搜索摘要或未实际打开的转载充当事实依据。
- 对生成图做本地排版/合成（用户明确要求时除外并记录）。
- 为通过校验虚填 `review` 字段，或跳过 compress → 审阅 → validate 流程。
- 绕过 `images finalize` 手工拼 URL；重试时更换 `clientRequestId` 或修改 JSON。
- 在门禁未通过或用户未授权时执行创建。

带图片时，校验输出中的 `type` 应为 `checklist`，且 `stage` 必须与本次流程的 reviewed 或 finalized 阶段一致。

## 回读与恢复

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" checklists lookup "$TRACK_ID" "$CLIENT_REQUEST_ID"
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" checklists get "$TRACK_ID" "$CHECKLIST_ID"
```

从创建响应或 `succeeded` 回执取得真实 `checklistId`。回读核对甲程、清单状态、`layout`、`usageMode`，逐项比较标题、全局顺序、分组和必核标记；核实 `items[].blocks` 的顺序、首个媒体、视频作品与分 P。若回读缺少所选样式或与提交不符，说明实际结果和未确认项，保留原请求和回执，勿另建一份。回执为 `gone` 时说明原清单已删除。迁移前的历史请求可能没有独立回执，用现有清单目录及内容核对。详细规则见[提交回执与恢复](../read-back-and-recovery.md)。
