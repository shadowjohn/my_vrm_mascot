# Local Traditional Chinese synthesis. One original line per WAV, no network.
param([switch]$Series)
$ErrorActionPreference = 'Stop'
$dest = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../output/q-comedy'))
[void][System.IO.Directory]::CreateDirectory($dest)
$tts = New-Object -ComObject SAPI.SpVoice
$voice = $tts.GetVoices('Language=404')
if ($voice.Count -lt 1) { throw 'A zh-TW SAPI voice is required.' }
$tts.Voice = $voice.Item(0)
Write-Output $tts.Voice.GetDescription()
$cues = @(
    @{ name='lights'; text='好啦，該睡覺囉。'; rate=0 },
    @{ name='one'; text='媽，留一格，我怕黑。'; rate=-1 }
)
if ($Series) {
    $cues = @(
        @{ name='tidy'; text='阿寶，把背景那些沒用的東西清掉。'; rate=-2 },
        @{ name='wait'; text='等一下！'; rate=-1 },
        @{ name='better'; text='上一張比較好看。'; rate=-2 },
        @{ name='name1'; text='大閔！'; rate=-2 },
        @{ name='love'; text='我們愛你！'; rate=-3 },
        @{ name='autograph'; text='爸，簽個名！'; rate=-1 }
    )
}
foreach ($cue in $cues) {
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Format.Type = 22
    $stream.Open((Join-Path $dest ($cue.name + '.wav')),3,$false)
    try {
        $tts.AudioOutputStream = $stream
        $tts.Rate = $cue.rate
        [void]$tts.Speak($cue.text)
    } finally { $stream.Close() }
}
