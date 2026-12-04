# Dự phòng cho lịch 7h sáng (runbook mục 4b): nếu GitHub chưa có dữ liệu hôm nay thì gọi `gh workflow run daily`.
# Dùng `gh` đã đăng nhập trên máy này; không lưu token nào mới. Đăng ký chạy 07:45 hằng ngày:
#   schtasks /Create /SC DAILY /ST 07:45 /TN "ai-daily-kick" /TR "powershell -NoProfile -ExecutionPolicy Bypass -File d:\ai_daily\scripts\kick-daily.ps1"
# Gỡ: schtasks /Delete /TN "ai-daily-kick" /F
$ErrorActionPreference = "Stop"
$repo = "pl1201/ai-daily"
${today} = [DateTime]::UtcNow.AddHours(7).ToString("yyyy-MM-dd")
$log = Join-Path $env:LOCALAPPDATA "ai-daily-kick.log"
function Write-Log([string]$msg) { "$([DateTime]::Now.ToString('s')) $msg" | Out-File -FilePath $log -Append -Encoding utf8 }

try {
  gh api "repos/${repo}/contents/data/${today}.json" --silent 2>$null
  if ($LASTEXITCODE -eq 0) { Write-Log "đã có dữ liệu ${today}, không làm gì"; exit 0 }
  gh workflow run daily --repo ${repo}
  if ($LASTEXITCODE -eq 0) { Write-Log "chưa có dữ liệu ${today}: đã gọi workflow daily" } else { Write-Log "gọi workflow lỗi (mã $LASTEXITCODE)" }
} catch {
  Write-Log "lỗi: $($_.Exception.Message)"
}
