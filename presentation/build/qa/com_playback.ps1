# Real PowerPoint playback test: reports PowerPoint's own view of the animation sequence and
# captures the screen after every click step of the running slideshow. Usage: -File com_playback.ps1 <deck> <outdir>
param([string]$deck, [string]$out)
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
New-Item -ItemType Directory -Force -Path $out | Out-Null
$ppt = New-Object -ComObject PowerPoint.Application
$p = $ppt.Presentations.Open($deck, -1, 0, -1)
$report = @()
foreach ($s in $p.Slides) {
  $seq = $s.TimeLine.MainSequence
  $clicks = 0; foreach ($e in $seq) { if ($e.Timing.TriggerType -eq 1) { $clicks++ } }
  $report += ("slide {0}: effects={1} clicks={2} transition={3} advOnTime={4}" -f $s.SlideIndex, $seq.Count, $clicks, $s.SlideShowTransition.EntryEffect, $s.SlideShowTransition.AdvanceOnTime)
}
$report | Out-File (Join-Path $out "report.txt") -Encoding utf8
$p.SlideShowSettings.ShowType = 1
$w = $p.SlideShowSettings.Run()
Start-Sleep 3
function Snap($name) {
  $b = [System.Windows.Forms.SystemInformation]::VirtualScreen
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($b.Left, $b.Top, 0, 0, $bmp.Size)
  $bmp.Save((Join-Path $out "$name.png")); $g.Dispose(); $bmp.Dispose()
}
$v = $w.View
for ($i = 1; $i -le $p.Slides.Count; $i++) {
  $v.GotoSlide($i); Start-Sleep -Milliseconds 1200
  Snap ("s{0:00}_k0" -f $i)
  $n = $p.Slides($i).TimeLine.MainSequence.Count
  $clicks = 0; foreach ($e in $p.Slides($i).TimeLine.MainSequence) { if ($e.Timing.TriggerType -eq 1) { $clicks++ } }
  for ($k = 1; $k -le $clicks; $k++) {
    $v.Next(); Start-Sleep -Milliseconds 2200
    if ($v.Slide.SlideIndex -ne $i) { "slide $i click $k advanced to another slide!" | Out-File (Join-Path $out "report.txt") -Append; break }
    Snap ("s{0:00}_k{1}" -f $i, $k)
  }
}
$v.Exit()
$p.Close(); $ppt.Quit()
"done" | Out-File (Join-Path $out "done.txt")
