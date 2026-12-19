# Passport OS 繁體中文安裝說明

本分支是上游 [manchunx7-bit/passport-os](https://github.com/manchunx7-bit/passport-os) 的台灣繁體中文版本，適用於 **FoloToy AI Passport（ESP32-C3、8 MB Flash）**。裝置介面、16 款應用程式、狀態/錯誤訊息與手機設定頁為台灣繁體中文，保留全部功能；Windows AI Passport Studio 與大部分上游文件不在本階段翻譯範圍。

## 台灣 22 縣市

城市目錄只含台灣 22 縣市：臺北市、新北市、桃園市、臺中市、臺南市、高雄市、基隆市、新竹市、嘉義市、宜蘭縣、新竹縣、苗栗縣、彰化縣、南投縣、雲林縣、嘉義縣、屏東縣、花蓮縣、臺東縣、澎湖縣、金門縣、連江縣（馬祖）。搜尋支援「馬祖」與臺/台異體；手機設定頁地區選單為北部、中部、南部、東部、離島，不再使用省份。新增縣市座標為縣市政府／行政中心附近 WGS84 近似值（內政部開放資料搜尋結果，四捨五入至 4 位小數），天氣以經緯度查詢；新增 catalog ID 為本機穩定 ID，不是 QWeather ID。

收音機 known place、城市選擇與 Radio Browser 查詢同樣只用台灣 22 縣市／地區，`country_code` 固定 `TW`；不保留非台灣 preset 作為預設。安全升級不會覆寫已保存的桃園等台灣設定，舊短名（例如「桃園」）可由 alias／座標還原為「桃園市」。若舊 profile 是非台灣自訂地點，開啟設定頁不會直接刪除名稱與座標；它會以自訂地點保留，地區清空，儲存後 `country_code` 改為 `TW`，收音機則 fallback 到臺北市查詢。沒有已保存城市時，手機設定頁預設臺北市，使用者仍可改選或自訂台灣地點與座標。

## 一鍵安裝頁

GitHub Pages 啟用後，安裝頁位於：

`https://<GitHub 帳號>.github.io/<repo 名稱>/`

安裝頁使用 ESP Web Tools。Manifest 與 BIN 檔由 GitHub Actions 建置後一併部署到同一個 Pages 站台，因此瀏覽器從同源位置下載韌體，不依賴 GitHub Release 附件的轉址或 CORS 設定。

使用前請注意：

- 使用桌面版 Chrome 或 Edge，透過 HTTPS 開啟安裝頁。
- 使用 USB 資料線連接裝置；選擇裝置時選 **USB JTAG/serial debug unit**（名稱可能依作業系統略有不同）。
- 只適用 FoloToy AI Passport / ESP32-C3 8 MB Flash，不要刷到其他 ESP32 裝置。
- ESP Web Tools 不能備份。刷入前請先以 AI Passport Studio 或 esptool 做 8 MiB 整片備份，並把備份保存在自己的電腦；備份包含 Wi-Fi、名片與 Muse 配對，不要公開上傳。

## 兩種安裝方式

| 方式 | 檔案與 offset | 影響 |
| --- | --- | --- |
| 安全升級（建議） | `passport-os-zh-tw-app.bin` @ `0x10000` | 只更新應用程式，正常情況下保留 Wi-Fi、名片、個人資料與 Muse 配對 |
| 完整重裝 | `passport-os-zh-tw-full.bin` @ `0x0` | 清除設定與配對，之後需重新設定 Wi-Fi、名片與 Muse |

安全升級時，ESP Web Tools 可能顯示 **Erase device** 核取方塊；必須保持**未勾選**，勾選會清除全部資料。

**絕對不要把 app.bin 手動寫到 `0x0`。** app.bin 只能寫到 `0x10000`；full.bin 才寫到 `0x0`。

## 備份與回滾

把 `COMx` 換成 Windows 序列埠，或在 macOS/Linux 換成 `/dev/ttyACM0` 等裝置路徑：

```bash
# 8 MiB 整片備份
esptool.py --chip esp32c3 --port COMx read_flash 0 0x800000 ai-passport-backup-8mb.bin

# 還原整片備份（會回到備份當下狀態，包含 Wi-Fi 與 Muse 配對）
esptool.py --chip esp32c3 --port COMx write_flash 0 ai-passport-backup-8mb.bin
```

若刷入中斷，先換 USB 資料線/埠、關閉占用序列埠的程式，再重試安全升級；無法開機時使用整片備份還原。

## GitHub repo、Release 與 Pages 流程

1. Fork 或建立自己的 repo 後，先在 GitHub 的 **Settings → Actions → General** 確認 Actions 可執行；fork 預設可能停用 workflow，需要手動啟用。
2. 在 **Settings → Pages** 將來源設為 **GitHub Actions**。
3. Push 到 `zh-tw`，或從 `zh-tw` 手動執行 **GitHub Pages installer** workflow：Actions 以 ESP-IDF 5.5.3 建置、驗證韌體，再把安裝頁、manifest、app/full BIN 與 `SHA256SUMS.txt` 部署到 Pages。Push 到 `main` 或從 `main` 手動執行只會建置檢查，**不會部署**，避免 fork 的簡體 `main` 覆蓋繁體安裝頁；workflow 使用單一 concurrency group 串行執行，部署 job 另有分支/tag 條件，不依賴執行順序。
4. Push 名稱含 `zh-tw` 的版本 tag（例如 `v0.2.0-rc.74-zh-tw.1`）時，**Build firmware** workflow 會建立 Release 並附上 app/full BIN 與 SHA-256；Pages workflow 也會部署該 tag 的安裝頁。不含 `zh-tw` 的 tag 不會部署 Pages。
5. Workflow 權限最小化：建置 job 只有 `contents: read`；Release job 才有 `contents: write`；Pages deploy job 才有 `pages: write` 與 `id-token: write`。

## 本機建置

需要 ESP-IDF 5.5.3：

```bash
bash tools/validate.sh --static
bash tools/validate.sh --firmware
python3 tools/prepare_pages_installer.py \
  --firmware-dir build/verified-firmware \
  --output _site
```

城市目錄以 `main/apps/home/cities.json` 為唯一來源。CMake 會在 build 目錄以 `tools/gzip_city_catalog.py` deterministic 產生 `cities.json.gz`（gzip mtime 0）再嵌入韌體；source tree 中舊的 `cities.json.gz` 不會被讀取，即使它是 stale 版本也不會進韌體。`build.sh` 一般/release/diag、`tools/validate.sh --firmware` 與 GitHub Actions 都經同一 CMake 路徑。

產物：

- `build/verified-firmware/passport-os.bin`：應用程式映像，寫入 `0x10000`。
- `build/verified-firmware/FoloToy-AI-Passport-full.bin`：完整映像，寫入 `0x0`。
- `_site/manifest-app.json`、`_site/manifest-full.json`：ESP Web Tools manifest。
- `_site/passport-os-zh-tw-app.bin`、`_site/passport-os-zh-tw-full.bin`、`_site/SHA256SUMS.txt`。

## 授權與致謝

- Passport OS 上游：<https://github.com/manchunx7-bit/passport-os>，MIT License，Copyright (c) 2026 FoloToy；本分支保留上游授權與 attribution。
- 字型：Noto Sans CJK TC，SIL Open Font License 1.1，授權文字見 `main/fonts/NotoSansCJK-OFL.txt`。
- ESP Web Tools：ESPHome 專案，安裝頁載入固定版本 `esp-web-tools@10.5.2`。
