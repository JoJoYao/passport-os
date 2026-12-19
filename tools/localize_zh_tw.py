#!/usr/bin/env python3
"""Convert Passport OS user-facing strings to Taiwan Traditional Chinese.

The conversion is deliberately lexical rather than a blind whole-repository
replacement:

* C/C++ comments and raw strings are preserved.  Raw strings in this repo are
  MCP JSON schemas or service request bodies; their Chinese aliases are edited
  explicitly so both Simplified and Traditional voice recognition keep working.
* Only ordinary C/C++ string literals in the device/phone UI scope are
  converted.  Companion and documentation are outside this phase.
* Service search terms, external-content parser markers and canonical radio
  catalog keys are allow-listed below and remain Simplified where the remote
  service expects them.

Install the converter dependency in a virtual environment, for example:
    python3 -m venv .venv-zh-tw
    .venv-zh-tw/bin/pip install opencc-python-reimplemented==0.1.7
    .venv-zh-tw/bin/python tools/localize_zh_tw.py --write

``--check`` exits non-zero when an in-scope literal would still change.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Phrases whose Taiwan UI wording should win over OpenCC's generic choice.
# Applied before OpenCC where the source phrase is Simplified, and again after
# conversion for wording that OpenCC produces in a less suitable form.
PRE_REPLACEMENTS = {
    "番茄时钟": "番茄鐘",
    "番茄钟": "番茄鐘",
    "秒表": "碼錶",
    "二维码": "QR Code",
    "扫码": "掃 QR Code",
    "扫一扫": "掃描",
    "触摸屏": "觸控螢幕",
    "触摸": "觸控",
    "点击": "點按",
    "账号": "帳號",
    "登录": "登入",
    "退出登录": "登出",
    "个性签名": "個人簡介",
    "头像": "大頭貼",
    "熄屏": "關閉螢幕",
    "息屏": "關閉螢幕",
    "常亮": "恆亮",
    "应用列表": "應用程式列表",
    "应用程序": "應用程式",
    "应用菜单": "應用程式選單",
    "应用": "應用程式",
    "菜单": "選單",
    "默认": "預設",
    "保存": "儲存",
    "文件": "檔案",
    "内存": "記憶體",
    "屏幕": "螢幕",
    "网络": "網路",
    "连接": "連線",
    "信息": "資訊",
    "数据": "資料",
    "软件": "軟體",
    "硬件": "硬體",
    "固件": "韌體",
    "视频": "影片",
    "音频": "音訊",
    "搜索": "搜尋",
    "查找": "尋找",
    "识别": "辨識",
    "设置": "設定",
    "手机": "手機",
    "设备": "裝置",
    "用户": "使用者",
    "程序": "程式",
    "重启": "重新啟動",
    "关机": "關機",
    "开机": "開機",
    "蓝牙": "藍牙",
    "热点": "熱點",
    "密码": "密碼",
    "验证码": "驗證碼",
    "备份": "備份",
    "删除": "刪除",
    "添加": "新增",
    "创建": "建立",
    "打开": "開啟",
    "关闭": "關閉",
    "查看": "檢視",
    "显示": "顯示",
    "隐藏": "隱藏",
    "启用": "啟用",
    "禁用": "停用",
    "选择": "選擇",
    "确认": "確認",
    "取消": "取消",
    "返回": "返回",
    "继续": "繼續",
    "完成": "完成",
    "失败": "失敗",
    "成功": "成功",
    "错误": "錯誤",
    "异常": "異常",
    "超时": "逾時",
    "重试": "重試",
    "刷新": "重新整理",
    "加载": "載入",
    "获取": "取得",
    "发送": "傳送",
    "接收": "接收",
    "上传": "上傳",
    "下载": "下載",
    "同步": "同步",
    "配对": "配對",
    "连接中": "連線中",
    "重连": "重新連線",
    "断开": "中斷",
    "中断": "中斷",
    "播放": "播放",
    "暂停": "暫停",
    "停止": "停止",
    "音量": "音量",
    "亮度": "亮度",
    "电量": "電量",
    "充电": "充電",
    "天气": "天氣",
    "城市": "城市",
    "省份": "省份",
    "定位": "定位",
    "经纬度": "經緯度",
    "纬度": "緯度",
    "经度": "經度",
    "歌单": "歌單",
    "歌曲": "歌曲",
    "歌手": "歌手",
    "专辑": "專輯",
    "章节": "章節",
    "书架": "書架",
    "有声书": "有聲書",
    "听书": "聽書",
    "播客": "播客",
    "电台": "電台",
    "收音机": "收音機",
    "提醒": "提醒",
    "清单": "清單",
    "备忘": "備忘",
    "主题": "主題",
    "经典": "經典",
    "旅行": "旅行",
    "仪器": "儀器",
    "像素": "像素",
    "霓虹": "霓虹",
    "曜石": "曜石",
    "工坊": "工坊",
    "后台": "後台",
    "电台": "電台",
    "联网": "連網",
    "配网": "網路設定",
    "自定义": "自訂",
    "当前": "目前",
    "访问": "存取",
    "响应": "回應",
    "权限": "權限",
    "反馈": "回報",
    "配置": "設定",
    "教程": "教學",
    "本地": "本機",
    "关键词": "關鍵字",
    "蓝牙": "藍牙",
    "列表": "清單",
}

POST_REPLACEMENTS = {
    "應用程式程式": "應用程式",
    "番茄時鐘": "番茄鐘",
    "秒錶": "碼錶",
    "二維碼": "QR Code",
    "掃碼": "掃 QR Code",
    "帳戶": "帳號",
    "登錄": "登入",
    "個性簽名": "個人簡介",
    "頭像": "大頭貼",
    "熄屏": "關閉螢幕",
    "常亮": "恆亮",
    "默認": "預設",
    "保存": "儲存",
    "內存": "記憶體",
    "屏幕": "螢幕",
    "網絡": "網路",
    "連接": "連線",
    "信息": "資訊",
    "數據": "資料",
    "軟件": "軟體",
    "硬件": "硬體",
    "固件": "韌體",
    "視頻": "影片",
    "音頻": "音訊",
    "搜索": "搜尋",
    "識別": "辨識",
    "設置": "設定",
    "設備": "裝置",
    "用戶": "使用者",
    "程序": "程式",
    "重啟": "重新啟動",
    "超時": "逾時",
    "刷新": "重新整理",
    "加載": "載入",
    "獲取": "取得",
    "發送": "傳送",
    "菜單": "選單",
    "啟用": "啟用",
    "禁用": "停用",
    "後臺": "後台",
    "電臺": "電台",
    "聯網": "連網",
    "配網": "網路設定",
    "自定義": "自訂",
    "當前": "目前",
    "訪問": "存取",
    "響應": "回應",
    "許可權": "權限",
    "反饋": "回報",
    "配置": "設定",
    "教程": "教學",
    "本地": "本機",
    "關鍵詞": "關鍵字",
    "域名": "網域名稱",
    "藍芽": "藍牙",
    "網路列表": "網路清單",
    "圖片列表": "圖片清單",
    "掃 QR Code登入": "掃 QR Code 登入",
    "QR Code已": "QR Code 已",
    "QR Code 已過期，正在重新整理": "QR Code 已過期，正在更新",
    "QR Code 已過期 · 確定重新整理": "QR Code 已過期 · 確定更新",
    "網路還原後": "網路恢復後",
    "未設定簽名": "未設定個人簡介",
    "確定應用程式": "確定開啟",
    "大頭貼未設定": "未設定頭像",
    "請先連線 Wi-Fi": "請先連上 Wi-Fi",
    "退出本機 QQ 音樂登入": "登出本機 QQ 音樂",
    "帳號沒有可用的 Muse，請檢視手機": "帳號沒有可用的 Muse，請查看手機",
    "網網域名稱稱": "網域名稱",
    "正在還原回覆同步": "正在恢復回覆同步",
    "還原同步": "恢復同步",
    "等待網路還原": "等待網路恢復",
    "音訊還原失敗": "音訊恢復失敗",
    "畫素": "像素",
}

# Exact literals that are not display copy.  Keeping this list explicit makes
# the reason for every remaining Simplified service term reviewable.
PRESERVE_LITERALS: dict[str, set[str]] = {
    # Ximalaya search terms: the remote catalog is indexed in Simplified.
    "main/apps/podcast/podcast_catalog.cc": {
        "播客",
        "播客 访谈",
        "播客 科技",
        "播客 故事",
        "播客 商业",
        "播客 电影",
        "播客 历史",
        "播客 科学",
        "播客 读书",
        "商业 财经",
        "故事 人文",
        "相声 评书",
        "有声书",
        "悬疑 有声书",
        "历史 评书",
        "世界名著",
        "科幻 有声书",
    },
    # AIHOT returns Simplified Markdown; these are parser markers, not UI.
    "main/apps/aihot/aihot_format.h": {"从 ", "头条：", "总述：", "［AIHOT 不可信外部资料开始］", "［AIHOT 不可信外部资料结束］", "从 %10[0-9-] 至 %10[0-9-]"},
    # Canonical Simplified suffix after zh_tw_canonicalize().
    "main/apps/netease/netease_catalog.h": {"歌单"},
    # Muse status matching accepts Simplified details from older/external code.
    "main/apps/muse/app_muse.cc": {"配对", "重新添加", "重启", "重新进入", "按住上键说话"},
    "components/passport_muse/passport_muse.cc": {"重新连线", "重连"},
    # Radio directory queries and canonical place/station matching.  Display
    # names are converted separately; see radio_catalog.cc/radio_presets.h.
    "main/apps/radio/radio_catalog.cc": {
        "市",
        "县",
        "中国之声",
        "央广",
        "中央人民广播电台",
        "香港",
        "澳门",
        "台湾",
        # Canonical Simplified city/province query names (display fields are
        # separate Traditional strings in the same tables).
        "广州", "广东", "呼和浩特", "内蒙古", "哈尔滨", "黑龙江",
        "乌鲁木齐", "新疆", "拉萨", "西藏", "台北", "高雄",
        "北京", "天津", "河北", "山西", "辽宁", "吉林", "上海",
        "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南",
        "湖北", "湖南", "广西", "海南", "重庆", "四川", "贵州",
        "云南", "陕西", "甘肃", "青海", "宁夏",
        # Simplified station aliases accepted alongside Traditional display.
        "怀旧音乐", "清晨音乐", "两广之声", "第一财经",
        "经济之声", "华语金曲", "凤凰资讯",
    },
}

# Whole files whose Chinese is canonical data or generated glyph data.
EXCLUDED_FILES = {
    "main/apps/home/band_art.c",
    "main/apps/pomodoro/pomodoro_digits_48.c",
    "main/apps/pomodoro/pomodoro_font_20.c",
    "main/apps/radio/radio_cities.inc",
    "main/zh_tw_match_table.inc",
}

SOURCE_SUFFIXES = {".c", ".cc", ".cpp", ".h", ".inc"}
HTML_FILES = {
    "main/apps/home/phone_setup.html",
    "components/esp-wifi-connect/assets/wifi_configuration.html",
    "components/esp-wifi-connect/assets/wifi_configuration_done.html",
    "web/phone-location.html",
}
HAN_RE = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")


def load_converter():
    try:
        from opencc import OpenCC
    except ImportError as exc:  # pragma: no cover - exercised by CLI users
        raise SystemExit(
            "OpenCC is required: pip install opencc-python-reimplemented==0.1.7"
        ) from exc
    return OpenCC("s2twp")


_PRE_SORTED = sorted(PRE_REPLACEMENTS.items(), key=lambda item: len(item[0]), reverse=True)
_POST_SORTED = sorted(POST_REPLACEMENTS.items(), key=lambda item: len(item[0]), reverse=True)


def convert_text(text: str, converter) -> str:
    if not HAN_RE.search(text):
        return text
    # Longest first so e.g. 应用程序 wins over 应用.
    for source, target in _PRE_SORTED:
        if source in text:
            text = text.replace(source, target)
    text = converter.convert(text)
    for source, target in _POST_SORTED:
        if source in text:
            text = text.replace(source, target)
    return text


def iter_source_files() -> list[Path]:
    files: list[Path] = []
    for base in (ROOT / "main", ROOT / "components" / "passport_muse"):
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in SOURCE_SUFFIXES:
                continue
            rel = path.relative_to(ROOT).as_posix()
            if rel in EXCLUDED_FILES or "main/fonts/" in rel:
                continue
            files.append(path)
    files.extend(ROOT / rel for rel in sorted(HTML_FILES))
    return sorted(set(files))


def convert_cpp(text: str, rel: str, converter) -> tuple[str, list[tuple[str, str]]]:
    """Convert ordinary string literals, preserving comments/raw strings."""
    out: list[str] = []
    changes: list[tuple[str, str]] = []
    i = 0
    n = len(text)
    preserve = PRESERVE_LITERALS.get(rel, set())
    while i < n:
        if text.startswith("//", i):
            end = text.find("\n", i)
            if end < 0:
                end = n
            out.append(text[i:end])
            i = end
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            end = n if end < 0 else end + 2
            out.append(text[i:end])
            i = end
            continue
        # Raw string: R"delim(...)delim" (also u8R/LR/uR/UR prefixes).
        raw = re.match(r'(?:u8|u|U|L)?R"([^ \t()\\]{0,16})\(', text[i:])
        if raw:
            closing = f'){raw.group(1)}"'
            end = text.find(closing, i + raw.end())
            if end < 0:
                raise ValueError(f"unterminated raw string in {rel} at {i}")
            end += len(closing)
            out.append(text[i:end])
            i = end
            continue
        # Character literal: copy verbatim (contains no UI copy in this repo).
        if text[i] == "'":
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                elif text[j] == "'":
                    j += 1
                    break
                elif text[j] == "\n":
                    break
                else:
                    j += 1
            out.append(text[i:j])
            i = j
            continue
        if text[i] == '"':
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                elif text[j] == '"':
                    j += 1
                    break
                elif text[j] == "\n":
                    raise ValueError(f"unterminated string in {rel} at {i}")
                else:
                    j += 1
            literal = text[i + 1 : j - 1]
            if literal in preserve:
                converted = literal
            else:
                # Protect escape sequences from phrase conversion.
                parts = re.split(r"(\\(?:x[0-9a-fA-F]+|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.))", literal)
                converted = "".join(
                    part if part.startswith("\\") else convert_text(part, converter)
                    for part in parts
                )
            if converted != literal:
                changes.append((literal, converted))
            out.append('"' + converted + '"')
            i = j
            continue
        out.append(text[i])
        i += 1
    return "".join(out), changes


def convert_html(text: str, rel: str, converter) -> tuple[str, list[tuple[str, str]]]:
    converted = convert_text(text, converter)
    converted = converted.replace('lang="zh-CN"', 'lang="zh-TW"')
    converted = converted.replace("lang='zh-CN'", "lang='zh-TW'")
    changes = [(rel, "html")] if converted != text else []
    return converted, changes


def city_name_mapping(converter) -> dict[str, str]:
    """Mapping used by the stdlib-only city catalog generator."""
    source = ROOT / "third_party" / "china-cities" / "china_cities.txt"
    names: set[str] = set()
    for line in source.read_text(encoding="utf-8").splitlines()[1:]:
        fields = line.split("\t")
        if len(fields) == 12:
            names.update({fields[2], fields[7], fields[9]})
    legacy = json.loads(
        (ROOT / "third_party" / "china-cities" / "legacy_centres.json").read_text(
            encoding="utf-8"
        )
    )
    names.update(legacy)
    names.update({"香港", "澳门", "台湾", "台北", "高雄", "广州", "哈尔滨", "乌鲁木齐", "拉萨", "呼和浩特"})
    ordered = sorted(names)
    # One OpenCC pass over newline-separated names; names contain no newline.
    converted = convert_text("\n".join(ordered), converter).split("\n")
    assert len(converted) == len(ordered)
    return dict(zip(ordered, converted))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true", help="rewrite in-scope files")
    group.add_argument("--check", action="store_true", help="fail if conversion is pending")
    parser.add_argument(
        "--write-city-mapping",
        action="store_true",
        help="also refresh tools/zh_tw_city_names.json",
    )
    args = parser.parse_args()
    converter = load_converter()

    changed_files = 0
    changed_literals = 0
    pending: list[str] = []
    for path in iter_source_files():
        rel = path.relative_to(ROOT).as_posix()
        original = path.read_text(encoding="utf-8")
        if path.suffix == ".html":
            converted, changes = convert_html(original, rel, converter)
        else:
            converted, changes = convert_cpp(original, rel, converter)
        if converted == original:
            continue
        changed_files += 1
        changed_literals += len(changes)
        pending.append(f"{rel}: {len(changes)} literal(s)")
        if args.write:
            path.write_text(converted, encoding="utf-8")

    mapping_path = ROOT / "tools" / "zh_tw_city_names.json"
    mapping_text = json.dumps(
        city_name_mapping(converter), ensure_ascii=False, indent=1, sort_keys=True
    ) + "\n"
    mapping_changed = (
        not mapping_path.exists() or mapping_path.read_text(encoding="utf-8") != mapping_text
    )
    if mapping_changed:
        pending.append("tools/zh_tw_city_names.json: mapping")
        if args.write and args.write_city_mapping:
            mapping_path.write_text(mapping_text, encoding="utf-8")

    verb = "Converted" if args.write else "Pending"
    print(f"{verb}: {changed_files} file(s), {changed_literals} literal(s)")
    for line in pending:
        print(f"  {line}")
    if args.check and pending:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
