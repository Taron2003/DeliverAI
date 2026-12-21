param([string]$what='all')
$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$work="$root\.venv\review6"
New-Item -ItemType Directory -Force -Path $work | Out-Null
if($what -ne 'word'){
 $office=New-Object -ComObject PowerPoint.Application
 $deck=$office.Presentations.Open("$root\reports\presentation.pptx",$true,$false,$false)
 try {
 foreach($slide in $deck.Slides){
  $slide.Export("$work\s$($slide.SlideIndex).png","PNG",1600,900)
  foreach($shape in $slide.Shapes){
   if($shape.HasTextFrame -and $shape.TextFrame.HasText){
    if($shape.TextFrame.TextRange.BoundHeight -gt $shape.Height+3){Write-Output "Check slide $($slide.SlideIndex) $($shape.Name)"}
   }
  }
 }
 } finally {$deck.Close()}
}
if($what -ne 'slides'){
 $word=New-Object -ComObject Word.Application
 $word.Visible=$false
 $word.DisplayAlerts=0
 try{
 foreach($file in @("reports\technical_report","Tools used")){
 $doc=$word.Documents.Open("$root\$file.docx",$false,$true)
 $doc.ExportAsFixedFormat("$root\$file.pdf",17)
 $doc.Close(0)
 }
 }finally{$word.Quit()}
}
