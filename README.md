# Shotweave · AI 影像创作工作台

**Wei Chen（陈微 / 尾鳍Vicky）** · MIT · 中文界面 · 离线使用

A local-first shot planner for AI-assisted filmmaking. Two agent skills connect screenplay beats to directing decisions. A standalone editor and a Python checker turn the shot list into frame-accurate timelines, continuity review notes and prompt sheets.

## 先试一场 12 秒的戏

下载 [Shotweave.html](Shotweave.html)，在现代桌面浏览器里打开即可。无需登录、安装或 API 密钥。先用内置的《末班渡船》试一次接戏检查。

1. 点击 S02，把首帧里的“右手”改成“左手”，点击字段外。工具列出 S01 的末态供核对。
2. 如果只是笔误，点“沿用上镜末态”。如果人物确实换手，回到上一镜把动作和末态写清楚。刻意跳接则在返修备注记录理由。
3. 移动镜头观察时间码。复制单镜提示词到你使用的视频工具，或导出全部 TXT。CSV 用于交接，JSON 用于恢复项目。
4. 点击“保存项目”备份。浏览器缓存只保存最近一个项目，换设备、清缓存或使用隐私模式可能丢失。请勿直接在聊天软件的文件预览中编辑。

工具按你记录的文字提示潜在接戏差异，不读取视频像素，不生成视频，不会把素材发到网络。使用外部模型前请检查素材授权。编辑器在字段失去焦点时应用修改，支持撤销最近 24 步。

## 两套 Agent Skills

将 [skills](skills) 下需要的完整子目录放进支持 SKILL.md 的客户端技能目录。也可以将相应 SKILL.md 作为工作说明交给助手。两套技能均可独立使用。

**编剧** · [shotweave-writer](skills/shotweave-writer/SKILL.md)

> 用 $shotweave-writer 写一场 12 秒无对白的渡口戏。一个没能上船的送信人，在最后一秒得到对方的回复。给出场景剧本、带秒数的 B 编号节拍和道具状态表。

**导演** · [shotweave-director](skills/shotweave-director/SKILL.md)

> 用 $shotweave-director 把前面的 B01 至 B03 拆成三镜，固定画面方向与持信手。给我 Shotweave JSON，24 fps，总时长 12 秒。把兔子图案的风险写在 note 里。

将 JSON 保存为 UTF-8 文件导入编辑器。也可要求只做一个长镜头，保持一个镜号，内部按秒拆动作。模型输出需人工审核。

## 项目格式与批量检查

参考 [ferry.json](examples/ferry.json)。项目包含 title、fps 和 shots。帧率支持 24、25、30，时长换算后须为整帧。编辑器支持 1–2000 镜，导入上限 8 MB。导入时仅保留下列已知字段。

| 字段 | 作用 |
| --- | --- |
| id / scene / beat | 唯一镜号、连续场景标识、剧作节拍编号 |
| seconds | 正数秒，单镜最长 86400 秒 |
| frame / camera / action / sound | 景别、运镜、表演调度、声音 |
| start / end | 首末状态。以相同顺序写手位、朝向、道具等 |
| refs / note | 人物与场景参考说明、内部备注。备注不写入生成提示词 |

除 seconds 外镜头字段均为字符串。相邻同场镜头的末态与首态去除首尾空白后逐字比较。换场不比较。缺场次、动作或状态会单独提示。时间区间左闭右开。类别列是人工标注，文字相同也可能有实际画面错误。

Python 3.9+ 仅需标准库。在项目根目录运行：

```sh
python3 shotweave.py examples/ferry.json --csv review.csv
python3 -m unittest discover -s tests -v
```

示例输出为 `3 shots | out 00:00:12:00`。退出码 0 表示无提示，1 表示需要复核，2 表示输入或文件错误。为保护已有记录，命令行不覆盖已有 CSV。命令行采用英文字段，编辑器导出中文字段及提示词。

## 研究与教学

比较纯文本与参考图两组生成结果时，复制同一份项目，固定镜号、时长和动作。在 note 记录模型版本、生成轮次、条件和人工判断；逐镜复看成片后再报告差异。不能把文本检查提示数直接当成视频错误率。欢迎用脱敏后的最小 JSON 样例和预期表现报告问题。

[MIT License](LICENSE) · This is an independent creative project.
