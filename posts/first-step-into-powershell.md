---
title: "My first step in using Powershell"
date: "2025-01-28"
time: "09:50 AM"
description: "Cleaning temporary files with PowerShell and setting up a Bash-style prompt without Oh My Posh."
tags: ["scripting"]
---

## Context

After a Windows reset, temp files and caches from tools such as Go and Yarn kept using a gigabyte or two a day. That made cleanup a good first task to automate in PowerShell.

## Imagination vs Reality

The initial idea was a polished script with options and arguments. After some experimenting, the interface came down to this.

```bash
cl [-All]
```

Simple as that, the command clears temp files in `%TEMP%` folder by default, and skip any warning. If `-All` option specified, it cleans cache file of Go, Yarn, Python,...

## Learned

Monica AI generated most of the script and suggested the command and factory patterns. The script keeps each language's cleanup command in a hash map and iterates over the entries.

Other things worth keeping handy were reloading the profile, basic control flow, and cmdlets such as `Get-Children`, `Remove-Item`, and `Copy-Item`. The original notes used `. %profile` to reload it.

## Styling

Once cleanup worked, the next experiment was making the prompt look like Bash. A search for “How to make powershell looks like unix bash” led to the customization docs.

You need to overwrite the `prompt` function in `%profile%` script.

```powershell
function prompt {
    $path = $ExecutionContext.SessionState.Path.CurrentLocation.Path
    $path = $path.Replace($HOME, "~").Replace("\", "/").toLower()
    $context = "livensmi1e@" + $env:COMPUTERNAME.toLower()
    Write-Host $context -NoNewline -ForegroundColor Green
    Write-Host ":" -NoNewline
    Write-Host $path -NoNewline -ForegroundColor Blue
    return "$ "
}
```

If we don't return `"$ "` and just write to host, then by default, powershell will return `"PS> "`. Now it looks almost exacly the unix bash.

Here is the result.

![Mimic bash appearance](../../assets/images/writings/result-1.png)

## Refs

- [Powershell Prompt Docs](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_prompts?view=powershell-7.5)
- [Change your Powershell prompt to look like bash](https://yetanotherchris.dev/2017-02-23-change-your-powershell-prompt-to-look-like-bash/)
- [Github Repository](https://github.com/livensmi1e/scripts/tree/main/powershell)
