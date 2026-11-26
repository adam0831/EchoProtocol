param([ValidateSet('baseline','materials','shadows','lighting','frames','glare','attack','done')][string]$Stage, [ValidateRange(0,5)][int]$Runs=0, [string]$Blocked='')

$ErrorActionPreference = 'Stop'
$path = 'D:/Projects/Faultline/AI/CHECKLIST.md'
$steps = [ordered]@{
    baseline = 'Take matching pictures before changing the foyer.'
    materials = 'Make the materials show up in the Windows game.'
    shadows = 'Fix the shadow warnings.'
    lighting = 'Balance the light in the foyer and at the entrance.'
    frames = 'Fix the trim around the foyer doors.'
    glare = 'Soften the white glare on the sidearm.'
    attack = 'Show the before and after pictures and open Attack.'
}
$notes = @{}
foreach ($key in $steps.Keys) {
    $log = "D:/Projects/Faultline/AI/test_runs/foyer_visual_$key.md"
    if (Test-Path -LiteralPath $log) {
        $report = Get-Content -LiteralPath $log -Raw
        if ($report -match '(?m)^Five checks passed\.') { $notes[$key] = 'Done: Five checks passed.' }
    }
}
$heading = '### Windows foyer graphics pass'
$progress = if($Stage -eq 'done'){'No step is running.'}else{"$($steps[$Stage]) $Runs of 5 checks passed."}
$content = [IO.File]::ReadAllText($path)
$content = [regex]::Replace($content,'(?m)^\*\*Now doing:\*\* [^\r\n]+',"**Now doing:** $progress",1)
$section = @($heading,'')
foreach ($key in $steps.Keys) {
    $marker = if ($notes[$key]) {'x'} elseif ($key -eq $Stage) { if ($Blocked) {'!'} else {'>'} } else {' '}
    $detail = if ($marker -eq 'x') {$notes[$key]} elseif ($marker -eq '!') {"Stuck: $Blocked"} elseif ($marker -eq '>') {"$Runs of 5 checks passed."}
    $section += "- [$marker] $($steps[$key]) $detail".TrimEnd()
}
$section += @('','[Foyer test records](test_runs/) · [Foyer pictures](references/foyer-visual-pass/)','','')
$content = [regex]::Replace($content,'(?ms)^### Windows foyer graphics pass\r?\n.*?(?=^### Windows bug check)', '')
$insertion = $content.IndexOf('### Windows bug check',[StringComparison]::Ordinal)
if($insertion -lt 0){throw 'Windows bug check heading is missing.'}
$content = $content.Insert($insertion, ($section -join [Environment]::NewLine))
$next = @($steps.Keys | Where-Object { !$notes[$_] -and $_ -ne $Stage } | ForEach-Object {$steps[$_]})
$roadmap = @('Feel the gun kick.','Compare our game with the examples for this action: feel the gun kick.',
    'Find five real examples for this action: reload with rounds left.')
$next = @($next + $roadmap | Select-Object -First 3)
$items = for ($i=0;$i -lt $next.Count;$i++) { "$($i+1). $($next[$i])" }
$newNext = (@('**Next three steps**','')+$items+@('','')) -join [Environment]::NewLine
$content = [regex]::Replace($content,'(?ms)^\*\*Next three steps\*\*\r?\n.*?(?=^Each step stays small)',$newNext,1)
if($notes['shadows']){
    $content = $content.Replace(
        '- [!] Compare the entrance and hall with Bodycam and rank the visual problems. Stuck: The comparison is ready. The shadow warnings still need a fix and five picture checks.',
        '- [x] Compare the entrance and hall with Bodycam and rank the visual problems. Done: See the foyer graphics pass for the repair and five rendered checks.')
}
[IO.File]::WriteAllText($path,$content,[Text.UTF8Encoding]::new($false))
$section
