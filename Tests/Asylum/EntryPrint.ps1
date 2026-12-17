# Print the chapter's brass lettering, porcelain sign and municipal seals into a single atlas.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$dir=New-Item -ItemType Directory -Force -Path "$PSScriptRoot/../../Saved/Verification/Arrival"
$sheet=[Drawing.Bitmap]::new(2048,1024)
$g=[Drawing.Graphics]::FromImage($sheet)
$g.SmoothingMode='AntiAlias'
$g.TextRenderingHint='AntiAliasGridFit'
$fmt=[Drawing.StringFormat]::new()
$fmt.Alignment='Center'
$fmt.LineAlignment='Center'
function Paint-Text($label,$x,$y,$size,$hex,$family='KaiTi') {
    $font=[Drawing.Font]::new($family,$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
    $ink=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml("#$hex"))
    $g.DrawString($label,$font,$ink,[Drawing.PointF]::new($x,$y),$fmt)
    $font.Dispose()
    $ink.Dispose()
}
function Paint-Frame($x,$y,$w,$h,$line,$hex) {
    $pen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml("#$hex"),$line)
    $g.DrawRectangle($pen,$x,$y,$w,$h)
    $pen.Dispose()
}
$g.Clear([Drawing.Color]::FromArgb(44,65,56))
Paint-Frame 21 20 2006 381 7 'ac8b53'
Paint-Frame 39 37 1970 346 3 '937952'
for($i=0;$i -lt 5;$i++) {
    $c='榕埔療養院'.Substring($i,1)
    $x=314+355*$i
    Paint-Text $c ($x+7) 230 303 '0c1412'
    Paint-Text $c $x 222 303 'b8793f'
    Paint-Text $c ($x-3) 215 303 'ffe1a0'
}
$paper=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(241,214,158))
$g.FillRectangle($paper,0,440,2048,584)
for($i=0;$i -lt 2;$i++) {
    $x=78+$i*160
    Paint-Frame ($x-68) 457 136 550 5 'a83521'
    Paint-Frame ($x-57) 465 114 532 2 'a83521'
    $t=@('榕埔鎮公所封','民國五十八年')[$i]
    for($j=0;$j -lt 6;$j++){ Paint-Text $t.Substring($j,1) $x (508+78*$j) 76 '34201b' 'SimSun' }
    Paint-Frame ($x-42) 879 93 89 6 'c3321d'
    Paint-Text '榕埔' ($x+5) 905 39 'c3321d'
    Paint-Text '鎮印' ($x+5) 945 39 'c3321d'
}
$g.FillRectangle([Drawing.Brushes]::Maroon,345,450,1690,554)
Paint-Frame 366 474 1650 501 12 'f3dcb7'
Paint-Text '封 存 勿 入' 1194 754 277 'ffebc4' 'SimSun'
$random=[Random]::new(1969)
for($i=0;$i -lt 24000;$i++) {
    $x=$random.Next(2048)
    $y=$random.Next(1024)
    $c=[Drawing.Color]::FromArgb($random.Next(18,107),95,64,39)
    $ink=[Drawing.SolidBrush]::new($c)
    $g.FillEllipse($ink,$x,$y,$random.Next(1,9),$random.Next(1,6))
    $ink.Dispose()
}
$sheet.Save((Join-Path $dir.FullName 'T_EntryPrint.png'),[Drawing.Imaging.ImageFormat]::Png)
$paper.Dispose()
$fmt.Dispose()
$g.Dispose()
$sheet.Dispose()