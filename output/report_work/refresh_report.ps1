$ErrorActionPreference = 'Stop'
$reportRoot = 'D:/PROJECTS/LABTRACK/output/report_work'
$reportWord = New-Object -ComObject Word.Application
$reportWord.Visible = $false
$reportWord.DisplayAlerts = 0
try {
    $reportDoc = $reportWord.Documents.Open('D:/PROJECTS/LABTRACK/output/LABTRACK_Project_Report.docx', $false, $false)
    $reportDoc.Repaginate()
    $reportDoc.Fields.Update() | Out-Null
    foreach ($reportToc in $reportDoc.TablesOfContents) { $reportToc.Update() }
    $reportDoc.Repaginate()
    foreach ($reportToc in $reportDoc.TablesOfContents) { $reportToc.UpdatePageNumbers() }
    foreach ($reportSection in $reportDoc.Sections) {
        foreach ($reportHeader in $reportSection.Headers) { $reportHeader.Range.Fields.Update() | Out-Null }
        foreach ($reportFooter in $reportSection.Footers) { $reportFooter.Range.Fields.Update() | Out-Null }
    }
    $reportDoc.Save()
    $reportDoc.ExportAsFixedFormat("$reportRoot/LABTRACK_Project_Report_verified.pdf",17)
    Write-Output ('Pages: ' + $reportDoc.ComputeStatistics(2))
    $reportDoc.Close(0)
} finally { $reportWord.Quit() }
