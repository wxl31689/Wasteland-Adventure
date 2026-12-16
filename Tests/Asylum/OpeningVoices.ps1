# Generate local scratch dialogue for the opening. Windows PowerShell 5.1, installed Mandarin voices.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$null=[Windows.Storage.Streams.DataReader,Windows.Storage.Streams,ContentType=WindowsRuntime]
$asTask=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1'} | Select-Object -First 1
$dir=New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot '../../Saved/Verification/Arrival/Dialogue')
foreach($line in @(
    @('Report','Huihui','封条被人动过。楼里，有人喊救命。',0.95),
    @('Call','Kangkang','我是派出所的。里面有人吗？',1.03),
    @('Answer','Yaoyao','有。',0.80)
)){
    $s=[Windows.Media.SpeechSynthesis.SpeechSynthesizer]::new()
    $voice=[Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object DisplayName -Match $line[1] | Select-Object -First 1
    if(!$voice){throw $line[1]}
    $s.Voice=$voice
    $s.Options.SpeakingRate=$line[3]
    $task=$asTask.MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream]).Invoke($null,@($s.SynthesizeTextToStreamAsync($line[2])))
    $stream=$task.GetAwaiter().GetResult()
    $read=[Windows.Storage.Streams.DataReader]::new($stream.GetInputStreamAt(0))
    $task=$asTask.MakeGenericMethod([uint32]).Invoke($null,@($read.LoadAsync([uint32]$stream.Size)))
    $bytes=[byte[]]::new($task.GetAwaiter().GetResult())
    $read.ReadBytes($bytes)
    $file=Join-Path $dir.FullName ($line[0]+'.wav')
    [IO.File]::WriteAllBytes($file,$bytes)
    Write-Output "$file $($bytes.Length)"
    $read.Dispose()
    $stream.Dispose()
    $s.Dispose()
}