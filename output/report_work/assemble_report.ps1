$ErrorActionPreference = 'Stop'
$reportRoot = 'D:/PROJECTS/LABTRACK/output/report_work'
$reportOutput = 'D:/PROJECTS/LABTRACK/output/LABTRACK_Project_Report.docx'
$reportWord = New-Object -ComObject Word.Application
$reportWord.Visible = $false
$reportWord.DisplayAlerts = 0
try {
    $reportDoc = $reportWord.Documents.Open("$reportRoot/cover.docx", $false, $false)
    $reportDoc.SaveAs2($reportOutput, 16)
    foreach ($reportPart in @('first.docx','certificate.docx','body.docx')) {
        $reportRange = $reportDoc.Range($reportDoc.Content.End - 1, $reportDoc.Content.End - 1)
        $reportRange.InsertBreak(2)
        $reportRange = $reportDoc.Range($reportDoc.Content.End - 1, $reportDoc.Content.End - 1)
        $reportRange.InsertFile("$reportRoot/$reportPart")
    }
    # Front-matter images and section borders are inherited from their source files.
    # Explicit page geometry avoids InsertFile's final-section inheritance.
    for ($reportIndex = 1; $reportIndex -le $reportDoc.Sections.Count; $reportIndex++) {
        $reportSection = $reportDoc.Sections.Item($reportIndex)
        $reportSection.PageSetup.PageWidth = $reportWord.CentimetersToPoints(21)
        $reportSection.PageSetup.PageHeight = $reportWord.CentimetersToPoints(29.7)
        $reportSection.PageSetup.SectionStart = 2
        if ($reportIndex -le 2) {
            $reportSection.PageSetup.LeftMargin = $reportWord.InchesToPoints(.8)
            $reportSection.PageSetup.RightMargin = $reportWord.InchesToPoints(.8)
        } elseif ($reportIndex -eq 3) {
            $reportSection.PageSetup.LeftMargin = $reportWord.InchesToPoints(1.2)
            $reportSection.PageSetup.RightMargin = $reportWord.InchesToPoints(.8)
        } else {
            $reportSection.PageSetup.LeftMargin = $reportWord.InchesToPoints(1.25)
            $reportSection.PageSetup.RightMargin = $reportWord.InchesToPoints(1)
            $reportSection.PageSetup.TopMargin = $reportWord.InchesToPoints(1)
            $reportSection.PageSetup.BottomMargin = $reportWord.InchesToPoints(1)
        }
    }
    foreach ($reportStyleName in @('TOC 1','TOC 2','TOC 3','Table of Figures')) {
        try {
            $reportStyle = $reportDoc.Styles.Item($reportStyleName)
            $reportStyle.Font.Name = 'Times New Roman'
            $reportStyle.Font.Size = 12
            $reportStyle.Font.Color = 0
            $reportStyle.ParagraphFormat.SpaceAfter = 4
            $reportStyle.ParagraphFormat.SpaceBefore = 0
            $reportStyle.ParagraphFormat.LineSpacingRule = 0
        } catch {}
    }
    $reportDoc.Repaginate()
    $reportDoc.Fields.Update() | Out-Null
    foreach ($reportToc in $reportDoc.TablesOfContents) { $reportToc.Update() }
    $reportDoc.Repaginate()
    foreach ($reportToc in $reportDoc.TablesOfContents) { $reportToc.UpdatePageNumbers() }
    $reportDoc.Save()
    $reportDoc.ExportAsFixedFormat("$reportRoot/LABTRACK_Project_Report.pdf",17)
    Write-Output ('Pages: ' + $reportDoc.ComputeStatistics(2))
    Write-Output ('Sections: ' + $reportDoc.Sections.Count)
    $reportDoc.Close(0)
} finally {
    $reportWord.Quit()
}
