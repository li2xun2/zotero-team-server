param(
    [string]$ZoteroDataDir = (Join-Path $env:USERPROFILE 'Zotero'),
    [string[]]$SkillName = @('team-library-ai-workflow.md', 'paper-writing-workflow.md', 'full-text-acquisition.md')
)

$ErrorActionPreference = 'Stop'
$skillDir = Join-Path $PSScriptRoot '..\skills'
$targetDir = Join-Path $ZoteroDataDir 'llm-for-zotero\skills'
New-Item -ItemType Directory -Force -Path $targetDir | Out-Null

foreach ($name in $SkillName) {
    $repoSkill = (Resolve-Path -LiteralPath (Join-Path $skillDir $name)).Path
    $target = Join-Path $targetDir $name
    Copy-Item -LiteralPath $repoSkill -Destination $target -Force
    Write-Host "Synced skill to: $target"
}
Write-Host 'Restart Zotero (or open a new Agent conversation) so the plugin reloads skills.'
