param([switch]$EncodeOnly, [switch]$Preview)
$ErrorActionPreference='Stop'
$work=Join-Path $PSScriptRoot '../../../output/rebuild-wei-rematch'
$shoot=Join-Path $PSScriptRoot 'shoot.cjs'
New-Item -Path $work -ItemType Directory -Force | Out-Null
Push-Location -LiteralPath $work
try {
  if (!$EncodeOnly) {
    node $shoot --scene calibrate.js --mode all --times '5.5,7.3,11.8,14.5,15.4,18.5,23.2,37.8,45.5,55' --width 720 --height 406 --out marks
    if ($LASTEXITCODE -ne 0) { throw 'Calibration failed' }
    if ($Preview) {
      node $shoot --scene scene.js --times '1,20.566666666666666,45.5,59.9' --out checks
      if ($LASTEXITCODE -ne 0) { throw 'Preview failed' }
      return
    }
    node $shoot --scene scan.js --mode verify --times 0 --out scanned --width 480 --height 270
    if ($LASTEXITCODE -ne 0) { throw 'Contact sampling failed' }
    python -B "$PSScriptRoot/audio/rematch.py"
    if ($LASTEXITCODE -ne 0) { throw 'Audio mix failed' }
    node $shoot --scene scene.js --mode main --out frames --width 1920 --height 1080 --fps 30 --duration 60 > render.log
    if ($LASTEXITCODE -ne 0) { throw 'Frame rendering failed' }
  }
  $report = Get-Content -Raw frames/shoot.json | ConvertFrom-Json
  if (($report.frames -ne 1800) -or ($report.fps -ne 30) -or ($report.used.Count -ne 20)) { throw 'Missing source or frame' }
  foreach($i in 0..1799) {
    if (!(Test-Path -LiteralPath ('frames/{0:D4}.jpg' -f $i))) {throw "Missing frame $i"}
  }
  ffmpeg -hide_banner -loglevel error -y -framerate 30 -start_number 0 -i frames/%04d.jpg -i audio/mix.wav -map 0:v:0 -map 1:a:0 -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset medium -crf 18 -maxrate 10500k -bufsize 16M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 60 3WA-MsWei-1v9-Rematch.mp4
  if ($LASTEXITCODE -ne 0) { throw 'Encoding failed' }
  node "$PSScriptRoot/check.cjs"
  if ($LASTEXITCODE -ne 0) { throw 'Movie validation failed' }
  Get-Item -LiteralPath 3WA-MsWei-1v9-Rematch.mp4 | Select-Object FullName,Length
} finally {
  Pop-Location
}
