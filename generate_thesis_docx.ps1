param(
    [string]$MarkdownPath = "接口自动化测试框架毕业论文.md",
    [string]$OutputPath = "接口自动化测试框架毕业论文.docx"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Escape-Xml {
    param([string]$Text)

    if ($null -eq $Text) {
        return ""
    }

    return $Text.
        Replace("&", "&amp;").
        Replace("<", "&lt;").
        Replace(">", "&gt;").
        Replace('"', "&quot;")
}

function Strip-InlineMarkdown {
    param([string]$Text)

    if ($null -eq $Text) {
        return ""
    }

    $clean = $Text -replace '`', ''
    $clean = $clean -replace "\*\*(.*?)\*\*", '$1'
    $clean = $clean -replace "\*(.*?)\*", '$1'
    return $clean.Trim()
}

function New-ParagraphXml {
    param(
        [string]$Text,
        [ValidateSet("left", "center", "right", "both")]
        [string]$Align = "left",
        [int]$FontSize = 24,
        [bool]$Bold = $false,
        [int]$SpacingBefore = 0,
        [int]$SpacingAfter = 160,
        [int]$Line = 360,
        [int]$FirstLine = 420,
        [bool]$KeepNext = $false
    )

    $text = Escape-Xml (Strip-InlineMarkdown $Text)
    $boldXml = if ($Bold) { "<w:b/>" } else { "" }
    $keepNextXml = if ($KeepNext) { "<w:keepNext/>" } else { "" }
    $indentXml = if ($FirstLine -gt 0) { "<w:ind w:firstLine='$FirstLine'/>" } else { "" }

    return @"
<w:p>
  <w:pPr>
    <w:jc w:val='$Align'/>
    <w:spacing w:before='$SpacingBefore' w:after='$SpacingAfter' w:line='$Line' w:lineRule='auto'/>
    $indentXml
    $keepNextXml
  </w:pPr>
  <w:r>
    <w:rPr>
      <w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:eastAsia='宋体'/>
      $boldXml
      <w:sz w:val='$FontSize'/>
      <w:szCs w:val='$FontSize'/>
    </w:rPr>
    <w:t xml:space='preserve'>$text</w:t>
  </w:r>
</w:p>
"@
}

function New-PageBreakXml {
    return @"
<w:p>
  <w:r>
    <w:br w:type='page'/>
  </w:r>
</w:p>
"@
}

function New-TableCellParagraphXml {
    param(
        [string]$Text,
        [bool]$Bold = $false,
        [string]$Align = "center"
    )

    $text = Escape-Xml (Strip-InlineMarkdown $Text)
    $boldXml = if ($Bold) { "<w:b/>" } else { "" }

    return @"
<w:p>
  <w:pPr>
    <w:jc w:val='$Align'/>
    <w:spacing w:before='0' w:after='80' w:line='300' w:lineRule='auto'/>
  </w:pPr>
  <w:r>
    <w:rPr>
      <w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:eastAsia='宋体'/>
      $boldXml
      <w:sz w:val='22'/>
      <w:szCs w:val='22'/>
    </w:rPr>
    <w:t xml:space='preserve'>$text</w:t>
  </w:r>
</w:p>
"@
}

function New-TableXml {
    param([string[]]$TableLines)

    if (-not $TableLines -or $TableLines.Count -lt 2) {
        return ""
    }

    $rows = @()
    foreach ($line in $TableLines) {
        $trimmed = $line.Trim()
        if ($trimmed -match '^\|\s*[-: ]+\|\s*[-:| ]+$') {
            continue
        }

        $cells = $trimmed.Trim('|').Split('|') | ForEach-Object { $_.Trim() }
        $rows += ,@($cells)
    }

    if ($rows.Count -eq 0) {
        return ""
    }

    $columnCount = $rows[0].Count
    if ($columnCount -le 0) {
        return ""
    }

    $cellWidth = [int](9000 / $columnCount)

    $gridXml = ""
    for ($i = 0; $i -lt $columnCount; $i++) {
        $gridXml += "<w:gridCol w:w='$cellWidth'/>"
    }

    $rowXml = ""
    for ($r = 0; $r -lt $rows.Count; $r++) {
        $isHeader = ($r -eq 0)
        $cellsXml = ""
        foreach ($cell in $rows[$r]) {
            $paragraphXml = New-TableCellParagraphXml -Text $cell -Bold $isHeader -Align "center"
            $cellsXml += @"
<w:tc>
  <w:tcPr>
    <w:tcW w:w='$cellWidth' w:type='dxa'/>
  </w:tcPr>
  $paragraphXml
</w:tc>
"@
        }

        $rowXml += @"
<w:tr>
  $cellsXml
</w:tr>
"@
    }

    return @"
<w:tbl>
  <w:tblPr>
    <w:tblW w:w='0' w:type='auto'/>
    <w:jc w:val='center'/>
    <w:tblBorders>
      <w:top w:val='single' w:sz='8' w:space='0' w:color='000000'/>
      <w:left w:val='single' w:sz='8' w:space='0' w:color='000000'/>
      <w:bottom w:val='single' w:sz='8' w:space='0' w:color='000000'/>
      <w:right w:val='single' w:sz='8' w:space='0' w:color='000000'/>
      <w:insideH w:val='single' w:sz='8' w:space='0' w:color='000000'/>
      <w:insideV w:val='single' w:sz='8' w:space='0' w:color='000000'/>
    </w:tblBorders>
  </w:tblPr>
  <w:tblGrid>
    $gridXml
  </w:tblGrid>
  $rowXml
</w:tbl>
"@
}

function Flush-Table {
    param(
        [System.Collections.Generic.List[string]]$BodyXml,
        [System.Collections.Generic.List[string]]$TableBuffer
    )

    if ($TableBuffer.Count -gt 0) {
        $BodyXml.Add((New-TableXml -TableLines $TableBuffer.ToArray()))
        $TableBuffer.Clear()
    }
}

$baseDir = if ($PSScriptRoot) { $PSScriptRoot } else { Get-Location }
$markdownFullPath = if ([System.IO.Path]::IsPathRooted($MarkdownPath)) { $MarkdownPath } else { Join-Path -Path $baseDir -ChildPath $MarkdownPath }
$outputFullPath = if ([System.IO.Path]::IsPathRooted($OutputPath)) { $OutputPath } else { Join-Path -Path $baseDir -ChildPath $OutputPath }

if (-not (Test-Path -LiteralPath $markdownFullPath)) {
    throw "未找到 Markdown 文件：$markdownFullPath"
}

$lines = Get-Content -LiteralPath $markdownFullPath -Encoding UTF8
$bodyXml = [System.Collections.Generic.List[string]]::new()
$tableBuffer = [System.Collections.Generic.List[string]]::new()

$state = "cover"
$majorHeadingCount = 0

foreach ($line in $lines) {
    $trimmed = $line.Trim()

    if ($trimmed -match '^\|.*\|$') {
        $tableBuffer.Add($trimmed)
        continue
    }

    Flush-Table -BodyXml $bodyXml -TableBuffer $tableBuffer

    if ($state -eq "cover") {
        if ($trimmed -eq "") {
            continue
        }

        if ($trimmed -eq "---") {
            $bodyXml.Add((New-PageBreakXml))
            $state = "body"
            continue
        }

        if ($trimmed -match '^#\s+(.+)$') {
            $bodyXml.Add((New-ParagraphXml -Text $Matches[1] -Align "center" -FontSize 36 -Bold $true -SpacingBefore 1600 -SpacingAfter 800 -Line 480 -FirstLine 0))
            continue
        }

        $bodyXml.Add((New-ParagraphXml -Text $trimmed -Align "center" -FontSize 28 -Bold $false -SpacingBefore 0 -SpacingAfter 320 -Line 360 -FirstLine 0))
        continue
    }

    if ($trimmed -eq "") {
        continue
    }

    if ($trimmed -eq "---") {
        continue
    }

    if ($trimmed -match '^##\s+(.+)$') {
        if ($majorHeadingCount -gt 0) {
            $bodyXml.Add((New-PageBreakXml))
        }
        $majorHeadingCount += 1
        $bodyXml.Add((New-ParagraphXml -Text $Matches[1] -Align "center" -FontSize 32 -Bold $true -SpacingBefore 120 -SpacingAfter 320 -Line 360 -FirstLine 0 -KeepNext $true))
        continue
    }

    if ($trimmed -match '^###\s+(.+)$') {
        $bodyXml.Add((New-ParagraphXml -Text $Matches[1] -Align "left" -FontSize 28 -Bold $true -SpacingBefore 120 -SpacingAfter 180 -Line 360 -FirstLine 0 -KeepNext $true))
        continue
    }

    if ($trimmed -match '^\d+\.\s+(.+)$') {
        $bodyXml.Add((New-ParagraphXml -Text $trimmed -Align "left" -FontSize 24 -Bold $false -SpacingBefore 0 -SpacingAfter 120 -Line 360 -FirstLine 0))
        continue
    }

    if ($trimmed -match '^\[\d+\]') {
        $bodyXml.Add((New-ParagraphXml -Text $trimmed -Align "left" -FontSize 24 -Bold $false -SpacingBefore 0 -SpacingAfter 120 -Line 360 -FirstLine 0))
        continue
    }

    if ($trimmed -match '^(关键词：|Key words:)') {
        $bodyXml.Add((New-ParagraphXml -Text $trimmed -Align "left" -FontSize 24 -Bold $false -SpacingBefore 80 -SpacingAfter 200 -Line 360 -FirstLine 0))
        continue
    }

    $bodyXml.Add((New-ParagraphXml -Text $trimmed -Align "both" -FontSize 24 -Bold $false -SpacingBefore 0 -SpacingAfter 160 -Line 360 -FirstLine 420))
}

Flush-Table -BodyXml $bodyXml -TableBuffer $tableBuffer

$sectionXml = @"
<w:sectPr>
  <w:pgSz w:w='11906' w:h='16838'/>
  <w:pgMar w:top='1440' w:right='1440' w:bottom='1440' w:left='1800' w:header='720' w:footer='720' w:gutter='0'/>
</w:sectPr>
"@

$documentXml = @"
<?xml version='1.0' encoding='UTF-8' standalone='yes'?>
<w:document xmlns:wpc='http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas'
            xmlns:mc='http://schemas.openxmlformats.org/markup-compatibility/2006'
            xmlns:o='urn:schemas-microsoft-com:office:office'
            xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
            xmlns:m='http://schemas.openxmlformats.org/officeDocument/2006/math'
            xmlns:v='urn:schemas-microsoft-com:vml'
            xmlns:wp14='http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing'
            xmlns:wp='http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
            xmlns:w10='urn:schemas-microsoft-com:office:word'
            xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
            xmlns:w14='http://schemas.microsoft.com/office/word/2010/wordml'
            xmlns:wpg='http://schemas.microsoft.com/office/word/2010/wordprocessingGroup'
            xmlns:wpi='http://schemas.microsoft.com/office/word/2010/wordprocessingInk'
            xmlns:wne='http://schemas.microsoft.com/office/2006/wordml'
            xmlns:wps='http://schemas.microsoft.com/office/word/2010/wordprocessingShape'
            mc:Ignorable='w14 wp14'>
  <w:body>
    $($bodyXml -join "`n")
    $sectionXml
  </w:body>
</w:document>
"@

$contentTypesXml = @"
<?xml version='1.0' encoding='UTF-8' standalone='yes'?>
<Types xmlns='http://schemas.openxmlformats.org/package/2006/content-types'>
  <Default Extension='rels' ContentType='application/vnd.openxmlformats-package.relationships+xml'/>
  <Default Extension='xml' ContentType='application/xml'/>
  <Override PartName='/word/document.xml' ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml'/>
</Types>
"@

$relsXml = @"
<?xml version='1.0' encoding='UTF-8' standalone='yes'?>
<Relationships xmlns='http://schemas.openxmlformats.org/package/2006/relationships'>
  <Relationship Id='rId1' Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument' Target='word/document.xml'/>
</Relationships>
"@

$tempRoot = Join-Path -Path ([System.IO.Path]::GetTempPath()) -ChildPath ("thesis-docx-" + [guid]::NewGuid().ToString())
$null = New-Item -ItemType Directory -Path $tempRoot
$null = New-Item -ItemType Directory -Path (Join-Path $tempRoot "_rels")
$null = New-Item -ItemType Directory -Path (Join-Path $tempRoot "word")

try {
    Set-Content -LiteralPath (Join-Path $tempRoot "[Content_Types].xml") -Value $contentTypesXml -Encoding UTF8
    Set-Content -LiteralPath (Join-Path $tempRoot "_rels\.rels") -Value $relsXml -Encoding UTF8
    Set-Content -LiteralPath (Join-Path $tempRoot "word\document.xml") -Value $documentXml -Encoding UTF8

    Add-Type -AssemblyName System.IO.Compression.FileSystem

    if (Test-Path -LiteralPath $outputFullPath) {
        Remove-Item -LiteralPath $outputFullPath -Force
    }

    [System.IO.Compression.ZipFile]::CreateFromDirectory($tempRoot, $outputFullPath)
}
finally {
    if (Test-Path -LiteralPath $tempRoot) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force
    }
}

Write-Output "已生成：$outputFullPath"
