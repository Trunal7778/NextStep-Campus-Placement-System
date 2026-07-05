$ErrorActionPreference = 'Stop'

$docPath = Join-Path $PSScriptRoot 'Project_placement.docx'
if (-not (Test-Path $docPath)) {
    throw "Document not found: $docPath"
}

# Word constants
$wdGoToPage = 1
$wdGoToAbsolute = 1
$wdSectionBreakNextPage = 2
$wdStatisticPages = 2
$wdActiveEndPageNumber = 3
$wdActiveEndSectionNumber = 2
$wdLineStyleSingle = 1
$wdLineWidth075pt = 6
$wdBorderTop = -1
$wdBorderLeft = -2
$wdBorderBottom = -3
$wdBorderRight = -4

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($docPath)

    # Capture original page location for CHAPTER 1.
    $findRange = $doc.Content.Duplicate
    $find = $findRange.Find
    $find.ClearFormatting()
    $find.Text = 'CHAPTER 1'
    $chapter1Before = $null
    if ($find.Execute()) {
        $chapter1Before = $findRange.Information($wdActiveEndPageNumber)
    }

    # Make sure there is a section boundary at the start of page 2.
    $page2Range = $doc.GoTo($wdGoToPage, $wdGoToAbsolute, 2)
    if ($page2Range -and $page2Range.Start -gt 0) {
        $insertPos = [Math]::Max(0, $page2Range.Start - 1)
        $doc.Range($insertPos, $insertPos).InsertBreak($wdSectionBreakNextPage)
    }

    # Recompute pages after section split.
    $totalPages = $doc.ComputeStatistics($wdStatisticPages)

    # Add optional section boundary at page 51 so border applies only up to page 50.
    $hasSectionAfter50 = $false
    if ($totalPages -ge 51) {
        $page51Range = $doc.GoTo($wdGoToPage, $wdGoToAbsolute, 51)
        if ($page51Range -and $page51Range.Start -gt 0) {
            $insertPos51 = [Math]::Max(0, $page51Range.Start - 1)
            $doc.Range($insertPos51, $insertPos51).InsertBreak($wdSectionBreakNextPage)
            $hasSectionAfter50 = $true
        }
    }

    # Determine section containing page 2.
    $page2RangeAfter = $doc.GoTo($wdGoToPage, $wdGoToAbsolute, 2)
    $sectionIndex = $page2RangeAfter.Information($wdActiveEndSectionNumber)
    $targetSection = $doc.Sections.Item($sectionIndex)

    # Apply page border only to target section (page 2 onward, and up to page 50 if split exists).
    foreach ($borderType in @($wdBorderTop, $wdBorderLeft, $wdBorderBottom, $wdBorderRight)) {
        $b = $targetSection.Borders.Item($borderType)
        $b.LineStyle = $wdLineStyleSingle
        $b.LineWidth = $wdLineWidth075pt
        $b.Color = 0
    }

    # Remove border from first section (title page) if present.
    $firstSection = $doc.Sections.Item(1)
    foreach ($borderType in @($wdBorderTop, $wdBorderLeft, $wdBorderBottom, $wdBorderRight)) {
        $b1 = $firstSection.Borders.Item($borderType)
        $b1.LineStyle = 0
    }

    # If page 51 split exists, remove border from the section after page 50.
    if ($hasSectionAfter50) {
        $lastSection = $doc.Sections.Item($doc.Sections.Count)
        foreach ($borderType in @($wdBorderTop, $wdBorderLeft, $wdBorderBottom, $wdBorderRight)) {
            $b2 = $lastSection.Borders.Item($borderType)
            $b2.LineStyle = 0
        }
    }

    # Global font baseline: body content style.
    $doc.Content.Font.Name = 'Times New Roman'
    $doc.Content.Font.Size = 12

    # Heading style sizes.
    try { $doc.Styles.Item('Heading 1').Font.Name = 'Times New Roman' } catch {}
    try { $doc.Styles.Item('Heading 1').Font.Size = 16 } catch {}
    try { $doc.Styles.Item('Heading 2').Font.Name = 'Times New Roman' } catch {}
    try { $doc.Styles.Item('Heading 2').Font.Size = 14 } catch {}

    # Explicitly enforce Chapter and sub-heading sizes by text pattern.
    foreach ($para in $doc.Paragraphs) {
        $txt = $para.Range.Text
        if (-not $txt) { continue }
        $trimmed = $txt.Trim()
        if ($trimmed -eq '') { continue }

        $para.Range.Font.Name = 'Times New Roman'

        if ($trimmed -match '^CHAPTER\s+\d+') {
            $para.Range.Font.Size = 16
            $para.Range.Font.Bold = 1
            continue
        }

        if ($trimmed -match '^\d+(\.\d+)+\s+') {
            $para.Range.Font.Size = 14
            $para.Range.Font.Bold = 1
            continue
        }

        if ($trimmed -match '^(Figure|Table)\s+\d+') {
            continue
        }

        $para.Range.Font.Size = 12
    }

    # Keep Chapter 1 on page 2 if formatting shifted it.
    $findRangeAfter = $doc.Content.Duplicate
    $findAfter = $findRangeAfter.Find
    $findAfter.ClearFormatting()
    $findAfter.Text = 'CHAPTER 1'
    if ($findAfter.Execute()) {
        $chapter1After = $findRangeAfter.Information($wdActiveEndPageNumber)
        if ($chapter1After -ne 2) {
            if ($chapter1After -lt 2) {
                # Push CHAPTER 1 to page 2 by inserting one page break right before it.
                $doc.Range($findRangeAfter.Start, $findRangeAfter.Start).InsertBreak(7)
            }
        }
    }

    $doc.Save()
    $doc.Close()
}
finally {
    if ($word -ne $null) {
        $word.Quit()
    }
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($doc) | Out-Null 2>$null
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null 2>$null
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}

Write-Output 'Formatting and border updates completed for Project_placement.docx'
