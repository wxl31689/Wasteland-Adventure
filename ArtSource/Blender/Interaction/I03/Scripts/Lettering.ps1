# First printing pass for the I03 paper shader. No external artwork or font files redistributed.
param([Parameter(Mandatory)][string]$OutputFile)
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath $OutputFile) { throw 'Choose an unused mask path' }
Add-Type -AssemblyName System.Drawing
$image = [Drawing.Bitmap]::new(2048,2048,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g = [Drawing.Graphics]::FromImage($image)
$g.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.Clear([Drawing.Color]::White)
function New-InkBrush([string]$tone) {
    return [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($tone))
}
$russet = New-InkBrush '#92352a'
$seal = New-InkBrush '#ad5038'
$carbon = New-InkBrush '#322f2b'
$faded = New-InkBrush '#786450'
$blue = New-InkBrush '#1b4262'
$rule = [Drawing.Pen]::new($russet,5.0)
$hair = [Drawing.Pen]::new($russet,2.25)
$grey = [Drawing.Pen]::new($faded,2.0)
$stub = [Drawing.Pen]::new($faded,3.0)
$stub.DashPattern = [single[]]@(6,5)
$fmt = [Drawing.StringFormat]::GenericTypographic.Clone()
$fmt.Alignment = [Drawing.StringAlignment]::Center
$fmt.LineAlignment = [Drawing.StringAlignment]::Center
function Write-SlipType($text,$face,$size,$style,$brush,$x,$y,$width) {
    $font = [Drawing.Font]::new($face,[single]$size,[Drawing.FontStyle]$style,[Drawing.GraphicsUnit]::Pixel)
    $saved = $g.Save()
    $g.TranslateTransform($x,$y)
    $factor = $width/$g.MeasureString($text,$font,5000,$fmt).Width
    $g.ScaleTransform($factor,1.0)
    $g.DrawString($text,$font,$brush,[single]0,[single]0,$fmt)
    $g.Restore($saved)
    $font.Dispose()
}
$g.TranslateTransform(32,30)
$g.DrawRectangle($rule,40,34,1904,894)
$g.DrawRectangle($hair,54,48,1876,866)
$g.DrawLine($stub,1506,8,1506,955)
foreach ($x in @(80,1476,1905)) {
    foreach ($y in @(75,887)) {
        $g.FillEllipse($russet,($x-6),($y-6),12,12)
    }
}
# Two hand-drawn wheat ears flanking the bakery name.
foreach ($sign in @(-1,1)) {
    $old = $g.Save()
    $g.TranslateTransform((780 + $sign*495),222)
    $g.ScaleTransform($sign,1)
    $g.DrawBezier($rule, -42,39, 32,12, 148,-15, 191,-93)
    for ($j=0;$j -lt 6;$j++) {
        $x=5 + 28*$j
        $y=21 - 8.6*$j - 1.3*$j*$j
        $inside = $g.Save()
        $g.TranslateTransform($x,$y)
        $g.RotateTransform((-78 + $j*2))
        $g.FillEllipse($russet,0,-9,54,15)
        $g.Restore($inside)
        $inside = $g.Save()
        $g.TranslateTransform(($x+9),($y+5))
        $g.RotateTransform((28 - 4*$j))
        $g.FillEllipse($russet,0,-6,57,14)
        $g.Restore($inside)
    }
    $g.Restore($old)
}
Write-SlipType 'C E D A R   H O L L O W' 'Georgia' 46 'Bold' $russet 780 124 694
Write-SlipType 'Bakery' 'Georgia' 164 'Bold, Italic' $russet 780 246 768
Write-SlipType 'W E S T   V I R G I N I A' 'Georgia' 34 'Regular' $faded 780 372 528
$g.DrawLine($hair,121,372,457,372)
$g.DrawLine($hair,1102,372,1433,372)
$g.DrawLine($grey,119,439,1434,439)
$g.DrawLine($grey,119,593,1434,593)
$g.DrawLine($grey,863,439,863,593)
Write-SlipType 'C U S T O M E R' 'Georgia' 26 'Bold' $russet 291 470 303
Write-SlipType 'D. MERCER' 'Courier New' 74 'Bold' $carbon 395 542 500
Write-SlipType 'O R D E R' 'Georgia' 26 'Bold' $russet 990 470 178
Write-SlipType 'CAKE   /   1' 'Courier New' 70 'Bold' $carbon 1154 542 497
Write-SlipType 'PICKUP · NOV 10 · 9 AM' 'Georgia' 86 'Bold' $carbon 775 696 1283
$g.DrawLine($hair,120,779,1434,779)
Write-SlipType 'P L E A S E   B R I N G   T H I S   S L I P' 'Georgia' 34 'Regular' $russet 774 838 913
Write-SlipType 'No.  0481' 'Courier New' 58 'Bold' $seal 1716 162 332
$g.DrawLine($hair,1573,235,1861,235)
Write-SlipType 'NOV  84' 'Courier New' 42 'Bold' $faded 1716 808 255
$old = $g.Save()
$g.TranslateTransform(1717,484)
$g.RotateTransform(-11)
$g.DrawEllipse($rule,-132,-132,264,264)
$g.DrawEllipse($hair,-119,-119,238,238)
Write-SlipType 'PAID' 'Georgia' 69 'Bold' $russet 0 0 197
$g.DrawLine($rule,-64,-56,64,-56)
$g.DrawLine($rule,-64,56,64,56)
$g.Restore($old)
# The reverse is inked upright after the player turns the long edge over.
$g.TranslateTransform(0,1024)
$g.TranslateTransform(816,455)
$g.RotateTransform(-6.3)
Write-SlipType 'Tomorrow' 'Segoe Script' 202 'Regular' $blue 0 0 1040
$fountain = [Drawing.Pen]::new($blue,4.5)
$g.DrawBezier($fountain, -377,145, -109,114, 234,109, 521,151)
$g.DrawBezier($fountain, 521,151, 558,156, 530,161, 420,162)
$g.Dispose()
$image.Save($OutputFile,[Drawing.Imaging.ImageFormat]::Bmp)
$image.Dispose()
