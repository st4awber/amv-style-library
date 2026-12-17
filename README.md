# AMV Style Library

[English](README.en.md) · [01–11 运镜与混剪](references/styles.md) · [12–22 文字 PV](references/typography.md) · [Sway 参数卡](references/sway-v8.md) · [26 秒静音样片](references/sway-v8.mp4)

给 Codex 用的 22 套人物混剪与文字 PV 风格。把参考片里的运镜、转场、景深和歌词排版拆成可复用的剪辑方法。可以让 Codex 按素材选风格，也可以只借用一个动作，例如保留现有剪辑，只把快速抖动换成跨镜头慢摆。

![由依第八版 Sway 的 32 张关键帧，依次展示眼神转场、分层歌词、吉他重奏和胶片收尾](references/frames/11.jpg)

*由依第八版 · Sway*　按行从左到右看。第一排看眼神如何从拖影中重新变清楚，第二排看歌词如何让开唱片，最后一排看同一段演奏怎样接成两个景别。

## 安装与第一次使用

在终端中选择适合当前系统的一条命令。需要 Git，已安装同名技能时先备份本地改动。

**Windows · PowerShell**

```powershell
git clone https://github.com/st4awber/amv-style-library.git "$HOME/.codex/skills/amv-style-library"
```

**macOS / Linux**

```bash
git clone https://github.com/st4awber/amv-style-library.git ~/.codex/skills/amv-style-library
```

也可以[下载 ZIP](https://github.com/st4awber/amv-style-library/archive/refs/heads/main.zip)，解压后将包含 `SKILL.md` 的目录改名为 `amv-style-library`，放到个人技能目录。重启 Codex 后，在能访问素材的项目里试试下面的提示词。

> 用 $amv-style-library 分析我提供的素材，选一套主风格。先列出三个适合做转场的时间点和理由。

> 按由依第八版 Sway 剪一条竖屏人物 AMV。慢摆跨镜头连续，眼神处落清，歌词向侧边退。沿用提供的音乐，不加转场音效。

> 只借用 Poker Face 的眼神切点和 I love you so 的文字景深。保留当前节奏、色调和画幅。

技能提供剪辑指引、参考图与参数工具。生成成片还需要当前项目的素材和渲染工具。用 Git 安装的副本可在仓库目录执行 `git pull --ff-only` 更新。

## 选风格

|编号|参考与抽帧|适合借用的手法|
|---|---|---|
|01|[MMV](references/frames/1.jpg)|漫画分镜、格线、静图景深|
|02|[logo工程 (仿)](references/frames/2.jpg)|发光片标、折线透视|
|03|[Candy Good Time](references/frames/3.jpg)|甜系贴纸、弹字、放射线|
|04|[Ins Transition](references/frames/4.jpg)|相册网格、界面内外连续变形|
|05|[Sweet Boy](references/frames/5.jpg)|聊天控件与歌词接力|
|06|[Pink Venom](references/frames/6.jpg)|舞台灯光、人物匹配切换|
|07|[I love you so](references/frames/7.jpg)|摄像机文字、透视消失点|
|08|[10K HOURS](references/frames/8.jpg)|日系相纸、网点、故事排版|
|09|[Gojo Fashion](references/frames/9.jpg)|杂志封面、实体翻页|
|10|[Poker Face](references/frames/10.jpg)|眼神切点、斜向拖影|
|11|[由依第八版 · Sway](references/frames/11.jpg)|大幅慢摆、平滑拉镜、分层歌词侧退|

## 文字 PV 与动态歌词

|编号|参考片 · 文件标注|主手法|
|---|---|---|
|12|Connect The World|翻字接力、同心排字|
|13|Clear · 4°|绕词转轴、拆字飞行|
|14|バカみたいに · 冷眸|反白局部、虚实焦点|
|15|もしも · Nanatsukaze|暖色过渡、词内点亮|
|16|春嵐 · 释意|撞色换拍、边缘文字回环|
|17|豆包大人做的纯文字PV · 夏日悠然Official|长音绕字、主次换焦|
|18|猛毒 · 豹二郎|双色翻面、字内侵蚀|
|19|神っぽいな · 冷眸|黑白竖列、轴心反相|
|20|妄想感伤代偿联盟 · 至冬能源协会核心专家米提亚|斜向移镜、逐字归位|
|21|像个笨蛋一样 · 三十|白底散字、跨字接力|
|22|燭光雨 · YioNya|拼字复现、套色撕裂|

> 用 $amv-style-library 做纯文字 MV。按人声拆词，用《Clear》的转轴接词和《妄想感伤代偿联盟》的斜向移动，长音停在主字上。不要人物、背景图或转场音效。

[逐片时间码和制作方法](references/typography.md) · [导出逐字曲线的 Python 脚本](scripts/type_motion.py)

```bash
python scripts/type_motion.py --style 20 --count 3 --beat 0.441 --fps 60
```

## Sway 的镜头怎么动

- **慢摆**　约 0.52 Hz，每次往返约 1.92 秒。基准单侧横移为画宽的 8.5%，纵移为画宽的 14.9%，按镜头增益和裁切余量调整。
- **拉镜**　切点两边共享锚点和方向，速度平滑升至峰值后回落。单侧时长 0.286–0.456 秒。
- **运动模糊**　沿相机轨迹采样 10–64 次，内部切点峰值曝光 147 ms。人物与文字分别曝光。
- **摄像机文字**　分两到三层进入，退场时依次侧移、缩小并淡出。投影后检查四角，避免大字穿屏。

[参考时间表](references/sway-v8.json) 包含 21 个镜头、20 个内部切点和 4 组歌词。换歌时请重新对齐乐句和动作。

## 独立使用 Python 工具

以下命令均在仓库根目录运行。阅读风格卡无需安装 Python 依赖。

### 导出镜头与文字参数

```bash
python scripts/sway_v8.py --fps 60 --csv camera.csv
python scripts/sway_v8.py --fps 60 --lyrics --csv lyrics.csv
```

仅需 Python 3 标准库。默认时间表在 60 fps 下生成 1,560 行镜头数据和 1,756 行文字平面数据，不含表头。坐标以画面中心为原点，横纵位移都以画宽为单位。脚本保护已有 CSV，请为新导出换文件名。自定义时间表和字段见[参数卡](references/sway-v8.md)。

### 抽取本地视频的参考帧

```bash
python -m pip install -r requirements.txt
python scripts/sample.py references/sway-v8.mp4 --start 2 --seconds 4 --out samples/demo
```

查看 `samples/demo/sway-v8.jpg`。图中标注原片秒数，终端的变化峰以所选片段起点为零。样片静音，音频峰列表为空。使用新输出目录以免覆盖同名图。

## 反馈与署名

[提交问题或风格建议](https://github.com/st4awber/amv-style-library/issues/new)时，请附风格名、时间点、预期效果和实际表现。请勿上传无权公开的素材。

详见[素材来源与使用说明](CREDITS.md)。本仓库尚未指定开源许可证。
