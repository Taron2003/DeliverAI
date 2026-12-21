$ErrorActionPreference='Stop'
$v=New-Object -ComObject SAPI.SpVoice
$v.Voice=$v.GetVoices().Item(1)
$v.Rate=0
Get-Content -Encoding UTF8 '8. Pitch video/narration.txt' | ForEach-Object {
 $key,$text=$_ -split '\|',2
 $file=New-Object -ComObject SAPI.SpFileStream
 $file.Open("$pwd\.venv\review6\$key.wav",3,$false)
 $v.AudioOutputStream=$file
 [void]$v.Speak($text)
 $file.Close()
}
