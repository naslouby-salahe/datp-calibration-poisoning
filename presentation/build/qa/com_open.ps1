# Opens decks in real PowerPoint via COM (Windows host); reports slide counts. Usage: powershell -File com_open.ps1 <win paths...>
param([string]$files)
$ppt = New-Object -ComObject PowerPoint.Application
foreach ($f in $files) {
  try { $p = $ppt.Presentations.Open($f, -1, 0, 0); "$f OK slides=" + $p.Slides.Count; $p.Close() } catch { "$f FAIL: " + $_.Exception.Message }
}
$ppt.Quit()
