# 强制指定控制台输出为 UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# 获取脚本所在的当前目录
$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location -Path $PSScriptRoot

# 运行 Python
& python -u "app.py"

Read-Host "运行完毕，按回车键退出..."