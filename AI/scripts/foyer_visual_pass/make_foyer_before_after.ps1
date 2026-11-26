$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$folder = 'D:/Projects/Faultline/AI/references/foyer-visual-pass'
$views = [ordered]@{
    approach = 'Front approach'
    foyer = 'Foyer toward the gallery'
    gallery = 'Gallery doorway'
    study = 'Study doorway'
}
$font = [System.Drawing.Font]::new('Segoe UI', 17)
$heading = [System.Drawing.Font]::new('Segoe UI Semibold', 25)
$ink = [System.Drawing.Brushes]::White
$tileWidth = 570
$tileHeight = 627
$rowHeight = 690
$final = if(Test-Path "$folder/glare_foyer.png"){'glare'}else{'frames'}

function Draw-Pair($paint, [string]$view, [int]$top) {
    $paint.DrawString($views[$view], $font, $ink, 22, $top)
    $pair = @("baseline_$view.png", "${final}_$view.png")
    for ($i = 0; $i -lt $pair.Count; $i++) {
        $path = Join-Path $folder $pair[$i]
        $photo = [System.Drawing.Image]::FromFile($path)
        try {
            $scale = [Math]::Min($tileWidth / $photo.Width, $tileHeight / $photo.Height)
            $width = [int]($photo.Width * $scale)
            $height = [int]($photo.Height * $scale)
            $paint.DrawImage($photo, 20 + $i * 590 + [int](($tileWidth - $width) / 2), $top + 35, $width, $height)
        } finally {
            $photo.Dispose()
        }
    }
}

function Save-Sheet([string]$Name, [string[]]$Rows) {
    $sheet = [System.Drawing.Bitmap]::new(1200, 65 + $Rows.Count * $rowHeight)
    $paint = [System.Drawing.Graphics]::FromImage($sheet)
    try {
        $paint.Clear([System.Drawing.Color]::FromArgb(22,22,24))
        $paint.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $paint.DrawString('Before', $heading, $ink, 20, 8)
        $paint.DrawString('After', $heading, $ink, 610, 8)
        for ($i = 0; $i -lt $Rows.Count; $i++) {
            Draw-Pair $paint $Rows[$i] (66 + $i * $rowHeight)
        }
        $sheet.Save((Join-Path $folder $Name), [System.Drawing.Imaging.ImageFormat]::Jpeg)
    } finally {
        $paint.Dispose()
        $sheet.Dispose()
    }
}

try {
    Save-Sheet 'foyer_before_after.jpg' @('foyer')
    Save-Sheet 'doorframes_before_after.jpg' @('gallery','study')
    Save-Sheet 'all_views_before_after.jpg' @('approach','foyer','gallery','study')
} finally {
    $heading.Dispose()
    $font.Dispose()
}
