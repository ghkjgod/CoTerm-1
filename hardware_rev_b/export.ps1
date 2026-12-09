param(
    [string]$KiCadRoot = 'D:\Program Files\KiCad\10.0',
    [switch]$SkipRender
)
$ErrorActionPreference = 'Stop'
$cli = Join-Path $KiCadRoot 'bin/kicad-cli.exe'
$sch = Join-Path $PSScriptRoot 'kicad/CoTerm-1_RevB.kicad_sch'
$pcb = Join-Path $PSScriptRoot 'kicad/CoTerm-1_RevB.kicad_pcb'
$dest = Join-Path $PSScriptRoot 'exports'
$cam = Join-Path $dest 'gerber_preview'
$sheets = Join-Path $dest 'sheets'
New-Item -ItemType Directory -Force $dest,$cam,$sheets | Out-Null
function Plot([string[]]$CliArgs) {
    & $cli @CliArgs
    if ($LASTEXITCODE -ne 0) { throw "KiCad export failed ($LASTEXITCODE) $CliArgs" }
}
& $cli sch erc --exit-code-violations -o (Join-Path $dest 'erc.rpt') $sch
$erc = $LASTEXITCODE
& $cli pcb drc --schematic-parity --refill-zones --save-board --exit-code-violations -o (Join-Path $dest 'drc.rpt') $pcb
$drc = $LASTEXITCODE
if ($erc -ne 0 -or $drc -ne 0) { exit 5 }
$python = Join-Path $KiCadRoot 'bin/python.exe'
& $python -B (Join-Path $PSScriptRoot 'design/check_design.py')
if ($LASTEXITCODE -ne 0) { throw 'Board interface check failed' }
& $python -B (Join-Path $PSScriptRoot 'design/keyboard_svg.py')
if ($LASTEXITCODE -ne 0) { throw 'Keyboard drawing export failed' }
& $python -B (Join-Path $PSScriptRoot 'design/interfaces.py')
if ($LASTEXITCODE -ne 0) { throw 'Interface generation failed' }
Plot @('sch','export','pdf','-o',(Join-Path $dest 'schematic.pdf'),$sch)
Plot @('sch','export','svg','-o',$sheets,$sch)
foreach ($svg in (Get-ChildItem -LiteralPath $sheets -Filter 'CoTerm-1*.svg')) {
    $suffix = ($svg.BaseName -replace '^CoTerm-1_RevB-?','') -replace ' ','_'
    if (!$suffix) { $suffix = 'root' }
    Move-Item -LiteralPath $svg.FullName -Destination (Join-Path $sheets "schematic_$suffix.svg") -Force
}
foreach($side in @('front','back')) {
    $view = if ($side -eq 'front') { 'F' } else { 'B' }
    $argsSvg = @('pcb','export','svg','--mode-single','--fit-page-to-board','--exclude-drawing-sheet','--layers',"$view.Cu,$view.Silkscreen,Edge.Cuts",'-o',(Join-Path $dest "pcb_$side.svg"))
    if ($side -eq 'back') { $argsSvg += '--mirror' }
    Plot ($argsSvg + $pcb)
    if (!$SkipRender){
        $camera = if ($side -eq 'front') { 'top' } else { 'bottom' }
        Plot @('pcb','render','--side',$camera,'--width','1800','--height','2000','--quality','basic','--background','transparent','--zoom','0.86','-o',(Join-Path $dest "pcb_$side.png"),$pcb)
    }
}
if (!$SkipRender) {
    $name = 'coterm-revb-' + [Guid]::NewGuid().ToString('N') + '.kicad_pcb'
    $bare = Join-Path ([IO.Path]::GetTempPath()) $name
    $modelRoot = (Join-Path $PSScriptRoot 'kicad').Replace('\','/')
    $payload = [IO.File]::ReadAllText($pcb).Replace('${KIPRJMOD}', $modelRoot)
    $payload = $payload.Replace('Front_assembly_envelope.wrl','Display_envelope.wrl')
    $render = @('pcb','render','--width','1900','--height','1700',
                '--quality','high','--background','transparent','--use-board-stackup-colors')
    try {
        [IO.File]::WriteAllText($bare,$payload,[Text.UTF8Encoding]::new($false))
        Plot ($render + @('--side','top','--rotate','-28,0,-24','--zoom','0.91',
                         '-o',(Join-Path $dest 'render_3d_front_iso.png'),$bare))
        Plot ($render + @('--side','bottom','--rotate','-30,0,24','--zoom','0.91',
                         '-o',(Join-Path $dest 'render_3d_rear_iso.png'),$pcb))
        Plot ($render + @('--side','top','--rotate','-31,0,-24','--zoom','0.91',
                         '-o',(Join-Path $dest 'CoTerm-1_RevB_3D_PCB_Render.png'),$pcb))
    } finally {
        Remove-Item -LiteralPath $bare -ErrorAction SilentlyContinue
    }
}
Plot @('pcb','export','gerbers','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts','-o',$cam,$pcb)
Plot @('pcb','export','drill','--format','excellon','--excellon-units','mm','--excellon-separate-th','-o',$cam,$pcb)
Plot @('pcb','export','ipcd356','-o',(Join-Path $cam 'CoTerm-1_RevB.d356'),$pcb)
Plot @('pcb','export','pos','--side','both','--format','csv','--units','mm','--exclude-dnp','-o',(Join-Path $dest 'placement.csv'),$pcb)
Plot @('pcb','export','stats','-o',(Join-Path $dest 'board_stats.txt'),$pcb)
Plot @('pcb','export','step','--subst-models','--force','-o',(Join-Path $dest 'CoTerm-1_RevB_PCB_3D.step'),$pcb)
Write-Output "ERC exit $erc, DRC exit $drc"


