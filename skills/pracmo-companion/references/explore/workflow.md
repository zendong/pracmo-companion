# 见闻与来源

见闻围绕一个知识点、观察或来源组织，便于用户回到甲程继续阅读。手工正文可以整理用户的观察或已核实的材料。URL 或视频来源先区分实际读取的正文或字幕与可核实的元信息。正文、时间点、逐段结论与事实性题目都需要原始证据。只有元信息时，保存来源和可核实的简短介绍，并说明取材缺口。收藏和打开都不能证明内容已看完。

要检索多条 B 站视频、网页或图像并组成专题时，先照[专题采集](curation.md)备料。

## 确定私人见闻集

按[甲程与授权](../track-reading.md)确认当前账号和 active 甲程，再查询其私人见闻集。以返回的名称、描述和真实 `collectionId` 确认目标；重名时让用户选择。通过 `isDefault` 识别系统项。系统项尚未持久化时可显式使用 `default`。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explore-collections list "$TRACK_ID"
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores list "$TRACK_ID" --collection-id "$COLLECTION_ID" --keyword "$KEYWORD" --limit 20
```

需要继续翻页时，沿用原集合、筛选条件并带 `--cursor "$NEXT_CURSOR"`。若用户要追加，继续用现有 ID。已有内容可复用时先回读验证。查不到用户指定的集，或保存时目标失效，保留草案并重新核对目的地。

用户授权创建新集时，按[请求合同](explore-json-contract.md)保留独立的 `collection.json` 和请求 ID。创建响应丢失时先查回执，拿到真实集合 ID 再投递。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explore-collections create "$TRACK_ID" "$DRAFT_DIR/collection.json" --dry-run
```

试跑成功且已获写入授权后，执行一次。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explore-collections create "$TRACK_ID" "$DRAFT_DIR/collection.json"
```

创建结果未知时查原请求。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explore-collections lookup "$TRACK_ID" "$COLLECTION_REQUEST_ID"
```

## 移动已有见闻

用 `explores get` 取得原 `exploreId` 和当前 `collectionId`。每条见闻只归一个集。如果已经在目标集，直接复用。如果在别的集，只在用户明确要求归集或移动后执行，写 `move.json`，例如 `{"fromCollectionId":"ORIGINAL_ID","collectionId":"TARGET_ID"}`。用回读到的真实原集 ID，旧见闻返回 `default` 时沿用该值。移动保留见闻 ID、内容版本、阅读记录和配套练习。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores move "$TRACK_ID" "$EXPLORE_ID" "$DRAFT_DIR/move.json"
```

响应有 `changed` 和实际目标集。结果未知时先 `explores get` 核对归属。已在目标集就交接原见闻，仍在预期原集才允许重试原文件，归属变化时与用户核对，保留其最新改动。

## B 站视频的提交门槛

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores video-info "$BILIBILI_URL"
```

自主选材须核实原站 BV 点赞数严格大于 1000。练成 CLI 返回时检查 `passesMinLikes: true`，并记录 `stats.likes`、`stats.favorites` 和 `checkedAt`。CLI 未取得数据时，按[公开检索回退](retrieval-tools.md)读同一 BV 的公开详情，并记录原站数据及实际核对时间。缺少可核实的数字按未知处理。

- 单条或批量提交的每条 B 站视频都要从原站公开视频详情核对真实 UP 主显示名和可取得的原站封面，须对应同一 BV。核对真实标题、规范 URL 和分 P；下载、登录受限等情况不要绕过。封面须为可访问的 HTTPS 原站图，不用搜索缩略图、占位图或其他视频封面，不用 UID 或猜测代替 UP 主。
- 在最终 `source_import` JSON 中写入已核实的 `sourceMetadata.author`，将可取得的原站 HTTPS 候选填入 `sourceMetadata.coverUrl`。手工多源使用视频块的 `config.uploaderName` 和 `config.coverUrl`，不能用裸链接绕过检查。
- B 站正式收录用 `explores add` 加 `--require-cover`。CLI 会复用或处理来源封面。多个视频须逐一成功。只用可公开的来源图，排除私人、带授权签名或需要登录的图片。`--dry-run` 离线校验，无法判断远端命中。
- 新提交结果的 `coverStatuses` 按来源顺序返回 `reused` 或 `uploaded`。普通非严格提交还可能返回 `fallback`（原图链接）或 `missing`（无图）。已成功的请求直接回读原见闻，核对见闻 ID 和 `coverUrl`，不重复创建。
- 缺作者、未取得托管封面或身份对不上时，该条标为「待补资料」，不提交，不依赖 App 补查；没有顺序依赖时不阻塞其余合格条目。只有用户委托选材时，才可在原范围内换为资料完整的候选。用户指定的原视频不擅自替换；无合格条目时不建空集。缺字幕本身不阻断，省略未核实的正文和时间点。
- 回读先核对真实见闻 ID 和原站 URL。有可用的 App 详情或界面时，检查 `config.coverUrl`、`config.uploaderName`、学习所需分 P，以及列表实际封面。如果实际以外链保存，用自然语言说明。`explores get` 未返回播放器配置时，用自然语言说明待验证的展示效果，不重复创建。

## 准备资料和见闻草案

- `authored` 用于手工正文。按用户确认的内容写文本和可靠的 HTTPS 链接，可引用当前账号拥有的固定资料版本。
- `source_import` 用于网页或视频导入。将来源、原站介绍、可选固定资料引用及独立备注分开提交。已核实的 B 站 BV 号与分 P 可按后端支持情况嵌入，其他情况保留来源链接。
- 用户要求另存或引用资料时，独立准备已核实的正文或字幕。相同规范化来源、标题和正文返回同一个固定版本。正文变化时重新准备，为后续的新见闻使用新回执。旧见闻按原版本回读。
- 只有链接或元信息时，省略 `materialRef`，也省略准备资料的步骤。资料正在处理时如实报告状态。失败时保留原回执，使用资料的恢复流程，避免在不知情的情况下替换引用版本。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" materials prepare "$DRAFT_DIR/material.json" --dry-run
```

试跑成功且已获写入授权后，执行一次。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" materials prepare "$DRAFT_DIR/material.json"
```

取得真实响应参数后回读。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" materials get "$MATERIAL_ID" --revision "$PREPARED_REVISION_ID"
```

`MATERIAL_ID` 取 `data.material.id`，`PREPARED_REVISION_ID` 取 `data.preparedRevisionId`。以它和 `data.material.id` 构造见闻的 `materialRef`，并保持来源 URL 一致。

## 读取 B 站字幕并生成正文块

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores subtitles "$BILIBILI_URL" > "$DRAFT_DIR/bilibili-subtitles.json"
```

命令只读 B 站公开接口，接受视频链接、短链或 BV 号，保留链接指定的分 P。优先尝试可读的人工轨道，找不到时尝试 B 站已发布的 AI 轨道。使用 `sourceMetadata` 核对规范地址、BV、分 P、真实作者和原站封面。命令返回 `ready` 且有 `block` 时，字幕正文为 `block.text`。段落按原字幕顺序保留，时间标记已清理，最多 50,000 个 Unicode 字符。`truncated: true` 表示正文已截断，交接时说明。

**有可读且可保存的完整字幕时，提交完整字幕正文。** 原样使用 `truncated: false` 的 `block.text`，保留其字词、标点、段落和顺序。CLI 的分段与时间轴解析完成后，Agent 不再整理、润色、纠错、删段、提炼或改写。观后笔记和观看任务放在独立备注块。用户明确只要链接时从其要求。

单视频 `source_import` 把原样的 `block.text` 写入 `explore.sourceBody`，保留原视频的 BV 和分 P。回读检查 `blocks[1].type == "text"`、`role == "body"`，并将文字与 CLI 输出逐字比较。来源介绍和观看等备注排在字幕后。多视频 `authored` 把平铺的 `{"type":"text","text":"原样字幕"}` 紧跟对应视频块。完整字段见[请求合同](explore-json-contract.md#b-站字幕正文)。

有可读字幕的单视频见闻在预检和实际保存时均加 `--require-source-body`。该选项会在正文为空时停止提交。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores add "$TRACK_ID" "$DRAFT_DIR/explore.json" --require-source-body --require-cover --dry-run
```

试跑成功且已获写入授权后，执行一次。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores add "$TRACK_ID" "$DRAFT_DIR/explore.json" --require-source-body --require-cover
```

元数据或字幕读取失败时，按[公开检索回退](retrieval-tools.md)启用 Agent Reach，保留已经核实的字段。回退取得的字幕须能证明对应同一讲次和分 P，完整、可保存，才按实际取得的原文保存和回读。用同讲次的可靠公开版本时，把字幕来源另记在备注中，主视频维持选定合集的原分 P。字幕缺失、受限、读取失败、`truncated: true` 或缺少全文使用权限时，记下仍存在的实际缺口。有完整字幕要求而仍无法取得时，记为待补，不能把截断文本、提炼或原站介绍登记为完整字幕。

## 补写已有见闻的字幕正文

先回读原见闻，记下真实 `exploreId`、`version` 和第一个来源块的 B 站 URL。将版本写入 `expectedVersion`，将该链接写入 `sourceUrl`，按上文规则将核实为同一讲次和分 P 的完整字幕正文原样写入 `sourceBody`。此操作用于单来源导入的 B 站见闻，正文块会新建或更新到来源的正下方。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores get "$TRACK_ID" "$EXPLORE_ID"
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores update-body "$TRACK_ID" "$EXPLORE_ID" body.json --dry-run
```

试跑成功且已获写入授权后，执行一次。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores update-body "$TRACK_ID" "$EXPLORE_ID" body.json
```

取得真实响应参数后回读。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores get "$TRACK_ID" "$EXPLORE_ID"
```

结果未知或版本冲突时先回读。回读文字与保存前已核实的字幕正文逐字相同即可确认成功。若原文有并发修改，按新版本重新核对改动后再提交。保留原见闻 ID、视频、其他内容块及所在见闻集。

## 顺序提交

向同一见闻集新建或追加多条见闻时，若有先后要求，先按用户指定的顺序、原讲次或内容依赖排好建议观看顺序。可以提前预检全部草案，正式提交时按排好的顺序逐条执行 `explores add`，禁止并发。

相邻两条不同见闻的正式提交间隔必须大于 1 秒，让提交时间体现建议观看顺序。上一条成功并用 `explores get` 回读确认后，实际等待 2 秒（如执行 `sleep 2`），再提交下一条。没有先后要求时无需额外等待。

当前见闻缺少必需资料、提交失败或结果未知时，暂停后续提交。按下节流程从第一条未确认的见闻恢复，避免跳过后补打乱顺序。

## 手写见闻配图

仅 `authored` 的正文图片块按[配图流程](../image-storage.md)处理。保留作品链接和视频地址，来源封面仍按上文处理。使用[图片清单和审阅字段](../checklist/checklist-image-grounding-and-review.md)，格式改为 `pracmo-explore-images@v1`，请求 ID 与见闻一致，按正文块位置核对图文对应关系。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images compress explore.authoring.json --manifest explore-images.json -o reviewed/explore-images.json
```

打开压缩成品，如实记录审阅结果。仅备稿时停在本地。已获上传授权时，逐步执行以下命令，任一步失败就停止。后续用生成的 `explore.json` 提交。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images validate --type explore --stage reviewed --manifest reviewed/explore-images.json explore.authoring.json
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images finalize --type explore --manifest reviewed/explore-images.json -o explore.json explore.authoring.json
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" images validate --type explore --stage finalized explore.json
```

## 提交、回读和恢复

以下为通用命令。B 站见闻在两条 `explores add` 命令末尾都加 `--require-cover`，完整字幕同时加 `--require-source-body`。

按[请求合同](explore-json-contract.md)准备每一条 `explore.json`。每条内容使用独立且稳定的请求 ID，保存最终准备提交的 JSON。用户只要草案时到本地校验为止。CLI 可在本地检查目的地、来源字段、分 P、块和固定版引用的形状。实际提交时由服务端核对归属与具体资源。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores add "$TRACK_ID" "$DRAFT_DIR/explore.json" --dry-run
```

试跑成功且已获写入授权后，执行一次。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores add "$TRACK_ID" "$DRAFT_DIR/explore.json"
```

取得真实响应参数后回读。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores get "$TRACK_ID" "$EXPLORE_ID"
```

对照 `trackId`、实际 `collectionId`、`exploreId`、标题、来源 URL、块顺序和引用的 `revisionId`。有字幕时也核对 `body` 文本与定稿相等。确认后按项记录结果，按[打开已保存的对象](../read-back-and-recovery.md#打开已保存的对象)交接标题和服务端返回的 `appOpenUrl` 或 `appDeepLink`。宿主无法打开时，给出「练成 App → 甲程详情 → 见闻集 → 目标集」。`lastOpenedAt` 只说明打开过，`readConfirmedAt` 表示用户主动确认看过当前版本。没有可信播放位置时保持未知。区分已保存、复用、失败与结果未知。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores lookup "$TRACK_ID" "$CLIENT_REQUEST_ID"
```

- 结果未知时查回执。返回 `succeeded` 就用真实 ID 回读，返回 `not_found` 才用同一 ID 和完全相同的文件重试。返回 `gone` 记录已删除。
- 明确失败时先处理具体问题。内容或目的地需要修改时，记录原失败，并为确认后的新内容生成新请求 ID。
- 批次里已有回执的条目保留其结果，继续处理失败或未知的条目。再次追加前读原集，按原集合 ID 提交本次新增项。以服务端 `created` 回执区分新增和重放，最终核对集合计数和成员顺序。

## 查看配套练习

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores practices "$TRACK_ID" "$EXPLORE_ID" --limit 20
```

响应有 `nextCursor` 时按同一见闻用 `--cursor "$NEXT_CURSOR"` 继续查询。核对服务端提供的真实题数、进行中或已完成状态，有合适内容时给出已有练习。查不到合适配套时，用户明确要求补题后再执行[练习流程](../exercise/workflow.md)，使用本见闻的最新 `sourceFingerprint`。正文取不到时说明证据缺口。

## 私人模型

仅用于用户明确要求提交到自己账号的私人见闻、跟练或清单。禁止私人分享。作者可另行在 App 投稿，审核通过后才允许其他账号公开体验。此处只执行私人收录。跟练与清单沿用各自的甲程和写入确认流程，使用下方同一条命令登记模型。拿到版本回执后分别按[跟练格式](../action/action-json-contract.md)或[清单格式](../checklist/checklist-json-contract.md)组装，不需要创建见闻或见闻集。只有写入见闻时才执行下方的见闻创建流程。

写入见闻时沿用上面的授权、甲程选择、见闻集列表和写入确认规则。先确认目标集可写、允许公开预览图，不生成私人分享链接。用户没有指定归属且存在多个候选时询问，禁止擅建甲程或改投默认集。

使用同一台机器上的已打包目录 `MODEL_DIR`，其中包含 `model.pm3d` 和 `poster.jpg`。CLI 自行读取本机受保护的密钥记录。不要打印、转贴、让用户在聊天提供密钥，或把密钥放进命令行、草稿、附件和公共存储。只有原始 GLB、HTML、下载链接、缺密钥或无权限时停止，说明缺少的条件。禁止改传明文或改用普通链接。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores upload-model "$TRACK_ID" "$MODEL_DIR" --dry-run
(umask 077 && pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" explores upload-model "$TRACK_ID" "$MODEL_DIR" > "$PRIVATE_WORKDIR/model-upload.json")
```

使用权限为 0700 的本地临时目录 `PRIVATE_WORKDIR`。由脚本读取回执，禁止把完整回执、草稿或下载密钥发到聊天。核对正式回执和预检的 `assetVersionId`、`sizeBytes` 完全一致。在见闻、跟练或清单创建请求的顶层，与 `clientRequestId` 同级，加入 `"modelReceipts":{"VERSION_FROM_RECEIPT":"MODEL_RECEIPT"}`。用实际的 assetVersionId 和 modelReceipt 替换占位符。多包逐一登记并按版本合并。块内只引用版本，禁止手写 modelAsset 或 modelSeal。写入前使用带回执的文件重新预检。回执和草稿文件权限 0600，用完删除。上传结果未知只重试同一包。登记成功还没有创建见闻。用同一账号、同一甲程、已确认的 `collectionId`，按[请求合同](explore-json-contract.md)构造 `authored` 草稿，按阅读顺序放观察提示及以下块。替换占位符。

```json
{"type":"model_3d","title":"机械键盘","config":{"assetVersionId":"VERSION_FROM_RECEIPT"}}
```

执行本页通用的 `explores add` 预检和正式写入，保留稳定的 `clientRequestId`。结果不明时先用 `explores lookup`，再用 `explores get` 验证账号下的目标甲程、集、见闻、块顺序、类型、块顶层 `assetVersionId` 和 `availability=ok`。只在回读一致后向本人返回 App 私人详情入口。没有打开 App 下载和交互的证据时只报告已保存。禁止生成分享链接、公开副本或转发模型文件。
