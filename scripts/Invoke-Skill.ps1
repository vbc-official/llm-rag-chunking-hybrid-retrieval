<#
.SYNOPSIS
PowerShell runner for standalone skill repository llm-rag-chunking-hybrid-retrieval.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/llm-rag-chunking-hybrid-retrieval'
)

$ErrorActionPreference = 'Stop'
$SkillId = '178'
$SkillSlug = 'llm-rag-chunking-hybrid-retrieval'
$RepoUrl = 'https://github.com/vbc-official/llm-rag-chunking-hybrid-retrieval.git'

$RequiredInputs = @(
    @{ Field = 'Corpus Profile'; Detail = 'Document formats (Markdown, HTML, PDF, code), average length, update frequency, and language.' },
    @{ Field = 'Access Control Requirements'; Detail = 'Tenant IDs, role permissions, or document visibility tags required at query time.' },
    @{ Field = 'Query Workload'; Detail = 'Expected query types (factoid, multi-hop synthesis, exact ID lookup) and latency SLA.' },
    @{ Field = 'Infrastructure Stack'; Detail = 'Vector/hybrid index engine, embedding model, and reranker endpoint or local model.' }
)
$Checklist = @(
    'Structure-aware ingestion and chunking pipeline with contextual headers.',
    'Hybrid dense + BM25 index with ACL metadata filtering.',
    'RRF fusion and cross-encoder reranking stage with relevance cutoff.',
    'Citation-grounded prompt template and retrieval recall@K benchmark report.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Hybrid Vector + BM25 RAG Chunking, Reranking, and Citations'
            Category = 'AI, LLM & Agent Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
