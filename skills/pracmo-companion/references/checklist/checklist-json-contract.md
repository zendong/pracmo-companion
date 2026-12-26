# 甲程清单 JSON 合同

Skill 保存本类型的新私有练法时，按[投稿预填资料](../publication-metadata.md)补齐 `publicationMetadata` 的适合谁、分类及标签；封面可选。不改变 API 对旧客户端的兼容性。

顶层只允许 `schemaVersion`、`clientRequestId`、`checklist`，有模型时另加 `modelReceipts`。版本固定为 `pracmo-track-checklist@v1`。

`clientRequestId` 长 8–64，只使用字母、数字、点、下划线、短横线，首字符为字母或数字。同一内容重试保持不变。

清单必填：`checklist.title`。可选：`checklist.layout`、`checklist.usageMode`、`checklist.scene`、`checklist.whenToUse`、`checklist.description`。`title` 不超过 200 个字符，`scene` 不超过 500，`whenToUse` 不超过 1000，`description` 不超过 2000。

`checklist.items` 至少包含一个清单项。每项必填 `title`（最多 255 个字符，同一清单内须唯一），可选 `isRequired`、`groupTitle`、`groupOrder`、`sortOrder`、`blocks`。未提供 `sortOrder` 时，服务端按输入顺序以 1000 为间隔补全。

每项最多 8 个 block。每个 block 使用 `{"blockType":"text","payload":{"text":"核对标准"}}` 这样的结构。文本、图片地址和链接字段放在 `payload` 对象内。支持下列五种 `blockType`。

| blockType | payload 必填 | 说明 |
|-----------|--------------|------|
| `text` | `text`（不超过 2000 个字符） | 判断标准或口径说明 |
| `image` | `url` | 创作阶段为 `asset://<assetId>`，正式提交使用[练成 OSS 回执](../image-storage.md)中的绝对 HTTPS URL；可选 `caption`（不超过 200 个字符） |
| `video_embed` | `url`、`config.videoSource`、`config.videoId` | 原站 HTTPS 作品页，国内清单支持 `bilibili` 和 `douyin`。使用对应 BV 号或抖音视频数字 ID。可选 `config.videoPage`、`config.title` 和 `config.coverUrl` |
| `model_3d` | `title`、`config.assetVersionId` | 标题 1 至 80 字，说明 `caption` 最多 200 字，禁止附带密钥或地址 |
| `link` | `url` | 必须是带 host 的绝对 HTTPS URL；可选 `title`（不超过 200 个字符） |

私人清单的模型先按[私人模型](../explore/workflow.md#私人模型)登记，按原顺序放入对应核对项的 `blocks`。仅使用版本回执，不写入图片清单。在请求顶层附上按版本索引的 `modelReceipts`。禁止私人分享。作者可另行投稿，审核通过后公开。

```json
{"blockType":"model_3d","payload":{"title":"机械键盘","config":{"assetVersionId":"VERSION_FROM_RECEIPT"}}}
```

`image` 的 payload **不得**携带 `privateObjectId`：开放 API 无法建立私有对象绑定，图片一律走最终化后的 HTTPS 地址。

图片内部来源和审阅信息保存在独立 `pracmo-checklist-images@v1` manifest，不发送给 Server。最终 checklist JSON 禁止 `assetId`、manifest、`asset://`、`file://`、data URL 或本地路径。

不得携带 accountId、trackId、`isTemplate`、`sourceType`、`sourceRefId`、分享/公开/审核状态、运行记录或打卡数据。Server 从 URL 和 API Key 绑定 owner 与 active 甲程，固定来源为 `manual`，并固定为可核对的清单内容（`is_template=0`）。

## 样式与使用方式

- `layout` 只能是 `illustrated`（图文，默认）、`ranked`（榜单）、`route`（路线）。三种样式都支持纯标题、图文和嵌入视频。
- `usageMode` 独立填写 `once`（一次性）或 `repeatable`（可重复）。兼容历史请求，省略此字段时服务端默认可重复。新建时主动写明选择，历史请求重试保持原 JSON。
- `groupTitle` 最多 100 字。组名相同的相邻条目形成一组，`groupOrder` 为组序整数。整张清单以 `sortOrder` 排序。混用未分组项时也要保持原顺序。不要添加单独的分组标题条目。
- 图片走既有图片审阅和最终化。嵌入视频直接使用已核实的原站作品页与对应 ID。B 站分 P 用从 1 开始的整数。抖音使用解析后的 `https://www.douyin.com/video/<数字ID>`。封面有可靠 HTTPS 来源才填写，视频不参与图片上传。不要把播放器 HTML、本地地址或下载地址填入 `url`。

## 可离线校验的样例

以下仅演示结构。不要提交示例 ID、示例视频或虚构内容。正式创建时按实际材料和授权替换，并补齐投稿预填资料。

### 图文 · 每次可重复

```json
{
  "schemaVersion": "pracmo-track-checklist@v1",
  "clientRequestId": "sample-camera-kit",
  "checklist": {
    "title": "拍摄前检查",
    "layout": "illustrated",
    "usageMode": "repeatable",
    "items": [
      {"title": "存储卡已装好", "isRequired": true},
      {"title": "已复习构图演示", "blocks": [
        {"blockType": "video_embed", "payload": {
          "url": "https://www.bilibili.com/video/BV1xx411c7mD",
          "config": {"videoSource": "bilibili", "videoId": "BV1xx411c7mD", "videoPage": 1}
        }}
      ]}
    ]
  }
}
```

### 榜单 · 按个人偏好排序

```json
{
  "schemaVersion": "pracmo-track-checklist@v1",
  "clientRequestId": "sample-film-picks",
  "checklist": {
    "title": "我想重看的两部电影",
    "layout": "ranked",
    "usageMode": "once",
    "description": "按个人重看意愿排列，看完一部勾一项。",
    "items": [
      {"title": "海街日记", "sortOrder": 1000, "blocks": [{"blockType": "text", "payload": {"text": "想再看看四姐妹一起吃饭的片段。"}}]},
      {"title": "步履不停", "sortOrder": 2000}
    ]
  }
}
```

### 路线 · 跨组保持站次

```json
{
  "schemaVersion": "pracmo-track-checklist@v1",
  "clientRequestId": "sample-riverside",
  "checklist": {
    "title": "河畔半日游",
    "layout": "route",
    "usageMode": "once",
    "items": [
      {"title": "渡口集合", "groupTitle": "上午", "groupOrder": 1, "sortOrder": 1000, "isRequired": true},
      {"title": "沿河散步", "groupTitle": "上午", "groupOrder": 1, "sortOrder": 2000},
      {"title": "桥头茶馆", "groupTitle": "午后", "groupOrder": 2, "sortOrder": 3000}
    ]
  }
}
```
