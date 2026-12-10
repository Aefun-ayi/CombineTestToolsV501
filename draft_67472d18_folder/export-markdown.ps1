$ErrorActionPreference = 'Stop'
$draftFile = Join-Path $PSScriptRoot 'draft.xml'
$markdownFile = Join-Path (Split-Path $PSScriptRoot -Parent) 'docs\测试工具箱v4.0-功能介绍与使用指南.md'
[xml]$guideXml = '<root>' + [System.IO.File]::ReadAllText($draftFile) + '</root>'
function Convert-Inline([System.Xml.XmlNode]$node) {
    if ($node.NodeType -eq [System.Xml.XmlNodeType]::Text) { return $node.Value }
    $body = (($node.ChildNodes | ForEach-Object { Convert-Inline $_ }) -join '')
    switch ($node.Name) {
        'b' { return "**$body**" }
        'em' { return "*$body*" }
        'br' { return '  ' + [Environment]::NewLine }
        default { return $body }
    }
}
$outputParts = [System.Collections.Generic.List[string]]::new()
$headingIndex = 0
$subheadingIndex = 0
foreach ($block in $guideXml.root.ChildNodes) {
    switch ($block.Name) {
        'title' { $outputParts.Add('# ' + (Convert-Inline $block)) }
        'h1' { $headingIndex++; $subheadingIndex = 0; $outputParts.Add("## $headingIndex. " + (Convert-Inline $block)) }
        'h2' { $subheadingIndex++; $outputParts.Add("### $headingIndex.$subheadingIndex " + (Convert-Inline $block)) }
        'p' { $outputParts.Add((Convert-Inline $block)) }
        { $_ -in 'ol','ul' } {
            $listItems = [System.Collections.Generic.List[string]]::new()
            $itemIndex = 0
            foreach ($item in $block.SelectNodes('li')) {
                $itemIndex++
                $prefix = if ($block.Name -eq 'ol') { "$itemIndex. " } else { '- ' }
                $listItems.Add($prefix + (Convert-Inline $item))
            }
            $outputParts.Add(($listItems -join [Environment]::NewLine))
        }
        'table' {
            $tableLines = [System.Collections.Generic.List[string]]::new()
            $rows = $block.SelectNodes('thead/tr | tbody/tr')
            $rowIndex = 0
            foreach ($row in $rows) {
                $cells = @($row.ChildNodes | Where-Object { $_.Name -in 'td','th' } | ForEach-Object { (Convert-Inline $_).Replace('|','\|').Replace([Environment]::NewLine,'<br>') })
                $tableLines.Add('| ' + ($cells -join ' | ') + ' |')
                if ($rowIndex -eq 0) { $tableLines.Add('| ' + ((@('---') * $cells.Count) -join ' | ') + ' |') }
                $rowIndex++
            }
            $outputParts.Add(($tableLines -join [Environment]::NewLine))
        }
    }
}
[System.IO.File]::WriteAllText($markdownFile, ($outputParts -join ([Environment]::NewLine + [Environment]::NewLine)) + [Environment]::NewLine, [System.Text.UTF8Encoding]::new($false))
Write-Output $markdownFile
