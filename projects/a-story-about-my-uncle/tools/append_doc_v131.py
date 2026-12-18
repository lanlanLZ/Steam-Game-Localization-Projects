"""Append §19 (v1.3.1: the hang root cause and the zero-movement fix) to 汉化工作-ASAMU.md."""
import io
import os

DOC = '__WORKSPACE__\\04_归档\\汉化总结-已合并-20261115\\汉化工作-ASAMU.md'

OLD_STATUS = '**当前状态（v1.3，2026-11-15 22:20）**：字幕层 + Scaleform 界面**全部汉化**——480 条字幕、335 条界面文本（主菜单/选项/选择关卡/额外内容/HUD/语言/制作人员），`fonts_en` 内 5 个 GFx 字体全部换成思源黑体补位字体，实机界面无方块。'
NEW_STATUS = ('**当前状态（v1.3.1，2026-11-15 23:30）**：字幕层 + Scaleform 界面**全部汉化**——480 条字幕、335 条界面文本（主菜单/选项/选择关卡/额外内容/HUD/语言/制作人员），`fonts_en` 内 5 个 GFx 字体全部换成思源黑体补位字体；**v1.3.1 修复了 v1.3「序章之后加载下一关卡死」的问题**（关卡包改为零位移重做，见 §19），实机全流程可通。')

OLD_RULE = '> 铁律：**已有对象的 ser_off 位移超过约 56 字节，加载必死循环**（CPU 200%、无对话框）。'
NEW_RULE = ('> 铁律 1：**已有对象的 ser_off 位移超过约 56 字节，加载必死循环**（CPU 200%、无对话框）。\n'
            '> 铁律 2（v1.3.1 实测补强）：**`CookedPC/Maps/*_LOC_INT.upk` 里对象哪怕只位移 76 字节、哪怕所有 bulk 绝对指针都已修正，加载照样卡死**；这批包唯一安全的改法是"零位移"——每个对象留在原 `ser_off`、保持原 `ser_size`，只在其内部把英文字符串换成中文（§19）。')

SECTION = r'''
---

## 19. v1.3.1：序章后加载卡死的根因与零位移修法（2026-11-15 23:30）

### 19.1 现象

v1.3 装好、界面全中文、实机通过序章 → **加载下一关时永久卡在加载画面**（事件日志 `Application Hang 1002`，进程不崩、CPU 不高）。还原成原版后同一存档能正常进关（用户实测："原版不卡"）。

### 19.2 二分定位

| 步骤 | 游戏内文件 | 用户实测 |
|---|---|---|
| 1 | `.int` + `Startup.upk` + `Startup_LOC_INT.upk` = 补丁版，8 个关卡包 = **原版** | **能进** |
| 2 | 换回全部 8 个补丁关卡包（重排版版） | **卡死** |

⇒ 界面/字体包（有大量对象位移，甚至把 4.7 MB 的字体挪了 21 MB）**完全没问题**；卡死只由**关卡包**引起。

### 19.3 先排除的假设：bulk 绝对指针

`SoundNodeWave` 的数据布局（**561 条实测全部成立**）：

```
[4B prefix][tagged properties][None FName 8B][trailer]
                                              trailer+12  = 绝对逻辑偏移 = trailer_abs+16（Ogg 数据起点）
                                              trailer+28  = 绝对逻辑偏移 = trailer_abs+32
                                              trailer+20/+24 = 音频字节数
                                              trailer+32  = b'OggS'
```

字符串变短后对象变小、后续对象前移，`trailer+12/+28` 这两个**绝对**指针必须跟着改。`patch_subs.py` 已经修好（8 包 `bulk refs repointed` 全部 62/62、48/48、12/12、26/26、20/20、96/96、14/14、28/28；审计 `ogg-mismatch 0`、音频逐字节相同），**但实机仍然卡死** ⇒ 指针不是根因。

### 19.4 根因

重排版本身。8 个包里后续对象的位移量是 −76 … −4,586 B（中文字幕一般比英文短，对象变小、累计前移）。原包**没有任何空洞**（首个 export 偏移 == `headers_size`，尾部恒为 −129 即 `base`），所以要么把对象整体前移，要么在中间留洞——前者实测卡死，后者没试（等价于给引擎一个"看似合法但布局变了"的包）。

结论：**这批 `_LOC_INT` 关卡包不能重排**。位移是唯一的差异变量，与 bulk 指针无关。

### 19.5 零位移做法（`patch_subs_inplace.py`）

1. 读原包 → `full = p.data[:p.base] + p.logical`（原样，不解压重排）；
2. 每个 `SoundNodeWave` 在原 `ser_off` 处**原地覆盖**新 blob，**不改 export 表**（`ser_off`/`ser_size` 一个字节都不动）；
3. 新 blob 必须与原 blob **等长**：先无填充重建 → 算 `delta = len(new) - len(old)` → 把 delta 吸收到 `SourceFilePath`（开发用源路径元数据，运行时从不读取，ANSI 编码 1 字节粒度，可增可减）→ 断言等长；
   - 不往 cue 文本尾部补空格：居中字幕会肉眼可见地左移；
4. 只按**原 chunk 的 uo/us** 重算 `co/cs` 重新压缩写出，chunk 数量与解压后边界全部保持原样。

属性序列固定为 `bLoopingSound, bManualWordWrap, Duration, NumChannels, SampleRate, RawPCMDataSize, Subtitles, LocalizedSubtitles, SourceFilePath, SourceFileTimestamp`；153 个 blob 里只有 9 个中文比英文长（`Maddie_Market_Hey` −2 ×4、`Maddie_Chasms_BewareOfWhat` −4、`Maddie_Chasms_GlowingPlants_Completed` −2、`Maddie_StarHaven_Wow` −2 ×2、`Fred_Part1_HelloNephew` −6），这些靠缩短 `SourceFilePath` 吸收。

### 19.6 产物与校验（`work/maps_v3/`）

| 包 | 原版字节 | v1.3.1 字节 | MD5 |
|---|---|---|---|
| AG-BeautifulCity | 3,322,943 | 3,294,989 | `c5c9e608268c14e09bcc70649ea26b4d` |
| AG-Darkcave | 3,000,029 | 2,978,796 | `f63bdf1e181cde16a5bc72ff43a72c67` |
| AG-Epilogue | 717,425 | 711,079 | `d0646ba889a810c53420fa5b73436603` |
| AG-IceCave | 2,099,314 | 2,083,472 | `8ab59a89587fd6f66655363efd950b4f` |
| AG-ParadiseCave | 1,743,218 | 1,732,446 | `56a834621f0590a03b3c2a04e7097247` |
| AG-StarHaven | 4,129,354 | 4,096,054 | `2e975a0b6ab5a73153666d6d4718f4f3` |
| AG-Workshop | 992,606 | 986,205 | `201c2eb93fcb4b8806873e7612159a9c` |
| TheCore | 1,296,434 | 1,286,158 | `3b982bf07e55130266e7c19273b2c08d` |

逐项校验：**export 偏移与长度漂移 0**、头部字节与原版完全一致（`header_identical True`）、所有差异字节都落在 `SoundNodeWave` 的 blob 内（`diff_outside 0`，各包 33,023–209,680 B）、音频 trailer 逐字节相同、中文字幕能正确解析回来、`logical` 总长度不变。

### 19.7 实机与发布包

- `install_maps_v3.py` 装入 8 个包（备份 `ASAMU\_backup_maps_1115_231929\`），用户实测（m00784）：**"能过"** ⇒ 根因确认、修复生效。
- 发布包 `发布/ASAMU_简体中文完整汉化_v1.3.1.zip`（65,993,909 B，17 条目，`testzip ok`），11 个数据文件与实机装的一版 md5 完全一致：`ASAMU.int` 20,990 `46793fcd…`、`Startup.upk` 51,471,836 `4887ef32…`、`Startup_LOC_INT.upk` 2,909,649 `30673432…`、8 个关卡包见上表。README 顶部已写明"v1.3.1 修复卡加载，请勿再用 v1.3"。
- 构建脚本：`build_release_v131.py`（复制 v1.3 目录 → 换 8 个关卡包 → 重算 manifest → 改 README → 打 zip）。

### 19.8 教训

1. **重排版是这批关卡包的禁忌**：`patch_subs.py` 的 `new_off` 全量重排 + 重写 export 表 + 重切 chunk 在语法上完全自洽（连 bulk 指针都修对了），引擎依然卡死；只有零位移能过。
2. **56 B 规则要按包类型分开看**：`Startup.upk`/`Startup_LOC_INT.upk` 里把 export 挪 21 MB 都没事，关卡包挪 76 B 就挂。做验证时不要用"小位移应该没事"做赌注，直接上零位移。
3. **等长替换的填充物要选"运行时不读"的字段**：`SourceFilePath` 是本作最理想的吸收器（ANSI、1 字节粒度、纯元数据）；文本字段补空格会影响排版，不能用。
'''


def main():
    raw = open(DOC, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    txt = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
    txt = txt.replace('\r\n', '\n')
    assert OLD_STATUS in txt, 'status line missing'
    assert OLD_RULE in txt, 'rule line missing'
    txt = txt.replace(OLD_STATUS, NEW_STATUS, 1)
    txt = txt.replace(OLD_RULE, NEW_RULE, 1)
    if '## 19. v1.3.1' not in txt:
        txt = txt.rstrip('\n') + '\n' + SECTION
    out = (b'\xef\xbb\xbf' if bom else b'') + txt.replace('\n', '\r\n').encode('utf-8')
    with open(DOC, 'wb') as f:
        f.write(out)
    print('written', len(out), 'bytes,', txt.count('\n') + 1, 'lines')


if __name__ == '__main__':
    main()
