# Print period wayfinding panels at 512 x 128 pixels per enamel plate.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$folder=Join-Path $PSScriptRoot '..\..\..\Saved\Verification\GateStudy\Interior'
New-Item -ItemType Directory -Path $folder -Force | Out-Null
$plates=@(
'門 診 部','掛 號 處','候 診 室','舊 處 置 室',
'消 毒 室','藥 品 庫','工 務 室','修 繕 間',
'送 餐 口','膳 食 室','配 膳 間','儲 藏 室',
'護 理 站','第 一 病 房','第 二 病 房','探 視 室',
'樓 梯 間','值 班 室','檔 案 室','休 息 室',
'←  門 診 部','工 務 部  →','←  中 庭','住 院 部  →',
'請 保 持 安 靜','非 請 勿 入','當 心 階 梯','此 路 不 通',
'榕 埔 療 養 院','一 樓   1 F','二 樓   2 F','請 勿 吸 煙',
'病 歷 室','交 班 紀 錄','轉 送 通 道','門  診  →',
'內 科 診 室','值 班 電 話','封 存 勿 動','消 毒 器 材',
'01','02','03','04','05','06','07','08','09','10','11','12',
'甲  櫃','乙  櫃','丙  櫃','院 務 文 件',
'緊 急 出 口','←  中央樓梯','後 勤 走 廊','清 潔 間',
'12','3','6','9')
$bitmap=[Drawing.Bitmap]::new(2048,2048)
$g=[Drawing.Graphics]::FromImage($bitmap)
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$fmt=[Drawing.StringFormat]::new()
$fmt.Alignment=$fmt.LineAlignment=[Drawing.StringAlignment]::Center
for($i=0;$i -lt $plates.Count;$i++){
    $x=($i%4)*512
    $y=[int][Math]::Floor($i/4)*128
    $bg='#173F3E'
    $fg='#F0E6C6'
    if ($i -in 3,24,25,26,27,31,38) {$bg='#7D3025'}
    if ($i -in 1,9,12,17,28,29,30 -or $i -ge 40) {$bg='#E3D4AB';$fg='#253937'}
    if ($i -ge 60) {$bg='#DFD2AF';$fg='#272724'}
    $brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($bg))
    $ink=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($fg))
    $pen=[Drawing.Pen]::new($ink,2)
    $g.FillRectangle($brush,$x,$y,512,128)
    if ($i -lt 60) {
        $g.DrawRectangle($pen,$x+8,$y+8,495,111)
        $g.DrawRectangle($pen,$x+13,$y+13,485,101)
        foreach ($off in 21,484) {$g.FillEllipse($ink,$x+$off,$y+61,6,6)}
    }
    $sz=if ($i -ge 60){110}elseif ($plates[$i].Length -gt 8){55}elseif($plates[$i].Length -gt 6){67}else{78}
    $font=[Drawing.Font]::new('Microsoft JhengHei',$sz,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
    $g.DrawString($plates[$i],$font,$ink,[Drawing.RectangleF]::new($x,$y-2,512,128),$fmt)
    $font.Dispose()
    $ink.Dispose()
    $pen.Dispose()
    $brush.Dispose()
}
$bitmap.Save((Join-Path $folder 'T_WardSigns.png'),[Drawing.Imaging.ImageFormat]::Png)
$fmt.Dispose()
$g.Dispose()
$bitmap.Dispose()
