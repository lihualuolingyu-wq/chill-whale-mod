param([string]$GameData,[switch]$Uninstall)
$ErrorActionPreference='Stop'
$Root=Split-Path $PSScriptRoot
try{
 if(!$GameData){
  $steam=(Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ea SilentlyContinue).SteamPath
  if($steam){
   $libs=@($steam)
   $vdf=Join-Path $steam 'steamapps\libraryfolders.vdf'
   if(Test-Path -LiteralPath $vdf){$libs+=Select-String -LiteralPath $vdf -Pattern '"path"\s+"([^"]+)"'|% {$_.Matches[0].Groups[1].Value.Replace('\\','\')}}
   foreach($lib in $libs){$candidate=Join-Path $lib 'steamapps\common\Chill with You Lo-Fi Story\Chill With You_Data';if(Test-Path -LiteralPath "$candidate\level3"){$GameData=$candidate;break}}
  }
 }
 if(!$GameData){$GameData=(Read-Host '请输入游戏的 Chill With You_Data 文件夹路径').Trim('"')}
 $GameData=(Resolve-Path -LiteralPath $GameData).Path
 if(!(Test-Path -LiteralPath "$GameData\sharedassets3.assets")){throw '未找到游戏资源。'}
 $exe=Join-Path (Split-Path $GameData) 'Chill With You.exe'
 if(Get-Process -Name 'Chill With You' -ea SilentlyContinue|Where-Object {$_.Path -eq $exe}){throw '请先退出游戏。'}
 $python=Join-Path $Root 'runtime\python.exe'
 if(!(Test-Path -LiteralPath $python)){
  $local=Get-Command python.exe -ea SilentlyContinue
  if(!$local){throw '请从 GitHub Releases 下载含运行环境的整合包。'}
  $python=$local.Source
 }
 $argsList=@("$Root\akazure\setup.py",$GameData)
 if($Uninstall){$argsList+='--uninstall'}
 & $python @argsList
 exit $LASTEXITCODE
}catch{Write-Host $_.Exception.Message -ForegroundColor Red;exit 1}
