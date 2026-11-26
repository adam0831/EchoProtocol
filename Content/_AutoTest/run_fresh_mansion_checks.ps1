param([Parameter(Mandatory = $true)][ValidateSet('start','default','retired','deleted','compare','handoff','windows','sky','hills_study','hills','hills_fix','hills_view','pines','pines_view','service_study','service_fit','service_repair','service_view','finish_wood','finish_stone','finish_tile','source_credits','service_plants','service_plants_view','service_blend','service_blend_view','ditch_study','ditch_grade','gate_study','ditch_outlet','guard_study','service_edge_colour','outlet_pipe','driveway_grade','guard_hut_fit','outlet_supports','drive_bed','ditch_preflight','landscape_before','landscape_references','landscape_grades','landscape_build','landscape_blendgrade','landscape_house_pad','landscape_drive_pad')][string]$State)
$ErrorActionPreference = 'Stop'
$root = 'D:/Projects/Faultline'
$map = if($State -in @('landscape_build','landscape_blendgrade','landscape_house_pad','landscape_drive_pad')){'/Game/Maps/L_EchoProtocol_Mansion_Landscape'}elseif($State -eq 'start'){'/Game/Maps/L_EchoProtocol_Mansion'}else{''}
$editor = 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$script = Join-Path $PSScriptRoot 'verify_fresh_mansion.py'
$path = "$root/AI/test_runs/mansion_fresh_$State.md"
$rows = [Collections.Generic.List[string]]::new()
$rows.Add("# Fresh mansion verification, $State")
$rows.Add('')
$rows.Add('Each run starts a fresh Unreal editor process and runs the real player in PIE. Scope covers native-source mesh and material audit, walk, crouch, jump, landing, and Kill Z respawn. The named stage adds its own asset or terrain checks.')
$rows.Add('')
$rows.Add('| Run | Result | Approved visible meshes | Walk cm | Jump cm | Finding |')
$rows.Add('| ---: | --- | ---: | ---: | ---: | --- |')

for ($i=1; $i -le 5; $i++) {
    $number=$i.ToString('00')
    $log="$root/Saved/Logs/Mansion-Fresh-$State-$number.log"
    $result="$root/AI/test_runs/mansion_fresh_${State}_$number.json"
    $line='"{0}/Faultline.uproject" {1} -nullrhi -unattended -NoLiveCoding -nosplash -MansionFreshState={2} -MansionFreshRun={3} -ExecCmds="py {4}" -abslog="{5}"' -f $root,$map,$State,$i,$script,$log
    $started=Get-Date
    $process=Start-Process -FilePath $editor -ArgumentList $line -WindowStyle Hidden -PassThru
    $timeout=if(($State -like 'service_*' -and $State -ne 'service_study') -or $State -like 'ditch_*' -or $State -in @('gate_study','guard_study','outlet_pipe','driveway_grade','guard_hut_fit','outlet_supports','drive_bed','ditch_preflight','landscape_before','landscape_references','landscape_grades','landscape_build','landscape_blendgrade','landscape_house_pad','landscape_drive_pad')){75000}else{45000}
    if (!$process.WaitForExit($timeout)) {
        Stop-Process -Id $process.Id
        $rows.Add("| $i | FAIL | | | | Unreal verification timed out. |")
        $rows | Set-Content -LiteralPath $path -Encoding UTF8
        throw "Verification timeout in $log"
    }
    if (!(Test-Path -LiteralPath $result) -or (Get-Item -LiteralPath $result).LastWriteTime -lt $started) {
        $rows.Add("| $i | FAIL | | | | No fresh result from Unreal. |")
        $rows | Set-Content -LiteralPath $path -Encoding UTF8
        throw "Missing fresh result in $log"
    }
    $entry=Get-Content -LiteralPath $result -Raw | ConvertFrom-Json
    $passed=$process.ExitCode -eq 0 -and $entry.passed -and $entry.run -eq $i -and $entry.stage -eq $State
    $status=if($passed){'PASS'}else{'FAIL'}
    $finding=if(!$passed){([string]$entry.error) -replace '\|','/'}
    elseif($entry.outlet_pipe){"$($entry.outlet_pipe.length_cm) cm assembled span. $($entry.outlet_pipe.bore_rays) open bore rays and $($entry.outlet_pipe.seam_wall_checks) joined wall checks. The footpath still passes."}
    elseif($entry.estate_drive_pad){"$($entry.estate_drive_pad.lane_probes) drive and $($entry.estate_drive_pad.guard_probes) guard pad probes at the shared entrance grade. The full ground audit also passed."}
    elseif($entry.estate_house_pad){"$($entry.estate_house_pad.probes) probes on the planned house pad. Range $($entry.estate_house_pad.min_z_cm) to $($entry.estate_house_pad.max_z_cm) cm. The full ground audit also passed."}
    elseif($entry.estate_ground){"$($entry.estate_ground.ground_probes) ground probes, $($entry.estate_ground.component_join_probes) joins and $($entry.estate_ground.eye_rays) view rays. Zero misses or deviations."}
    elseif($entry.landscape_before){"Confirmed the backup and all four matched camera views. The current map still plays."}
    elseif($entry.landscape_references){"Verified at least five credited, saved project photos. The current map still plays."}
    elseif($entry.landscape_grades){"Verified the saved grade data, flat areas and proposed walking grade."}
    elseif($entry.ditch_preflight){"Preflight confirmed $($entry.ditch_preflight.obstructed_probes) obstructed ditch probes. Both new ground areas and the footpath passed their checks. Ditch installation is blocked."}
    elseif($entry.outlet_foundation){"Verified $($entry.outlet_foundation.ground_probes) repaired ground probes and $($entry.outlet_foundation.joint_probes) points under both pipe joints. The footpath still passes."}
    elseif($entry.drive_bed){"All $($entry.drive_bed.saved_ground_points) driveway, apron and hut ground points still hit. The existing footpath still passes."}
    elseif($entry.driveway_grade){"$($entry.driveway_grade.probes) samples repeated. Driveway support: $($entry.driveway_grade.driveway_hits) of $($entry.driveway_grade.driveway_probes). The footpath still passes."}
    elseif($entry.ditch_outlet){"Verified the outlet grade and $($entry.ditch_outlet.plan_clearance_cm) cm of nominal edge clearance. Completed the existing footpath walk."}
    elseif($entry.gate_reference_photos){"$($entry.gate_reference_photos) real photos. Candidate width $($entry.gate_native_width_cm) cm. The service path still passes."}
    elseif($entry.guard_reference_photos){"$($entry.guard_reference_photos) built entrance photos and the guard hut comparison verified. The service path still passes."}
    elseif($entry.rock_colour_transition){"Original $($entry.rock_colour_transition.provider_textures) source textures. Crop contrast $($entry.rock_colour_transition.contrast_before) to $($entry.rock_colour_transition.contrast_after). The service path still passes."}
    elseif($entry.ditch_grade){"$($entry.ditch_grade.probes) ditch ground measurements repeated. The service path still passes."}
    elseif($entry.ditch_reference_photos){"$($entry.ditch_reference_photos) real photos and the comparison sheet verified. The service path still passes."}
    elseif($entry.service_edge_blend){"$($entry.service_edge_blend.overlap_points) supporting-ground checks. Walked $($entry.service_walk.travelled_cm) cm out and back in $($entry.service_walk.time_seconds) s."}
    elseif($entry.service_plant_contacts){"$($entry.service_plant_contacts.Count) rooted plants. Walked $($entry.service_walk.travelled_cm) cm out and back in $($entry.service_walk.time_seconds) s."}
    elseif($entry.service_walk){"Walked $($entry.service_walk.travelled_cm) cm out and back in $($entry.service_walk.time_seconds) s. $($entry.service_corridor_checks) ground probes hit."}
    elseif($entry.oak_finish){'Oak material, three source textures and 1.2 m repeat verified.'}
    elseif($entry.floor_finish){"Three source textures and $($entry.floor_finish.parameters.RealSizeMeters) m repeat verified."}
    elseif($entry.source_credits){"All $(@($entry.source_credits.PSObject.Properties).Count) current provider links matched a license credit."}
    else{'Player recovered at the verified mansion spawn.'}
    $rows.Add("| $i | $status | $($entry.visible_meshes.Count) | $($entry.walk_cm) | $($entry.jump_cm) | $finding |")
    $rows | Set-Content -LiteralPath $path -Encoding UTF8
    Write-Output "$State run $i $status. $finding"
    if (!$passed) {throw "Fix and restart the five-run sequence. See $log"}
    $checklist=Join-Path $root 'AI/scripts/mansion_live_checklist.py'
    if (Test-Path -LiteralPath $checklist){
        $python='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-611-0_26.1112.611.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe'
        & $python $checklist --checks-passed $i | Out-Null
        if($LASTEXITCODE -ne 0){throw 'Could not update the live checklist'}
    }
}
