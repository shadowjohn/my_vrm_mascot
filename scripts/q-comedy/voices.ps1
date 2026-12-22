# Local Traditional Chinese synthesis. One original line per WAV, no network.
$ErrorActionPreference = 'Stop'
$dest = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../output/q-comedy'))
[void][System.IO.Directory]::CreateDirectory($dest)
$tts = New-Object -ComObject SAPI.SpVoice
$voice = $tts.GetVoices('Language=404')
if ($voice.Count -lt 1) { throw 'A zh-TW SAPI voice is required.' }
$tts.Voice = $voice.Item(0)
Write-Output $tts.Voice.GetDescription()
foreach ($cue in @(
    @{ name='lights'; text='好啦，該睡覺囉。'; rate=0 },
    @{ name='one'; text='媽，留一格，我怕黑。'; rate=-1 }
)) {
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Format.Type = 22
    $stream.Open((Join-Path $dest ($cue.name + '.wav')),3,$false)
    try {
        $tts.AudioOutputStream = $stream
        $tts.Rate = $cue.rate
        [void]$tts.Speak($cue.text)
    } finally { $stream.Close() }
}
