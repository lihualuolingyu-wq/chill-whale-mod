param([string]$Model,[string]$GameData,[switch]$Uninstall)
$ErrorActionPreference='Stop'
$Root=Split-Path $PSScriptRoot
function Digest($file){
 $f=[IO.File]::OpenRead($file); $alg=[Security.Cryptography.SHA256]::Create()
 try{return [BitConverter]::ToString($alg.ComputeHash($f)).Replace('-','').ToLowerInvariant()}
 finally{$alg.Dispose();$f.Dispose()}
}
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
 if(!$Uninstall -and !$Model){
  Add-Type -AssemblyName System.Windows.Forms
  $dialog=New-Object Windows.Forms.OpenFileDialog
  $dialog.Filter='PMX (*.pmx)|*.pmx';$dialog.Title='选择 Akazure 大肥鱼模型（请先解压作者原包）'
  if($dialog.ShowDialog() -ne 'OK'){exit 1};$Model=$dialog.FileName;$dialog.Dispose()
 }
 $rt=Join-Path $Root '.runtime';$venv=Join-Path $rt 'venv';$python=Join-Path $venv 'Scripts\python.exe'
 if(!(Test-Path $python)){
  [void][IO.Directory]::CreateDirectory($rt)
  $launcher=Get-Command py.exe -ea SilentlyContinue
  if($launcher){ $has312=$false;try{ & $launcher.Source -3.12 -c 'import sys' 2>$null;$has312=($LASTEXITCODE -eq 0) }catch{}; if($has312){ & $launcher.Source -3.12 -m venv $venv; if($LASTEXITCODE){throw '创建运行环境失败。'} } }
  if(!(Test-Path $python)){
   Write-Host '首次安装，正在下载本地转换工具和 Python 3.12。'
   $download=Join-Path $rt 'uv.zip'
   $ProgressPreference='SilentlyContinue'
   Invoke-WebRequest -UseBasicParsing 'https://github.com/astral-sh/uv/releases/download/0.13.12/uv-x86_64-pc-windows-msvc.zip' -OutFile $download
   if((Digest $download) -ne '12c4aa5774d2924cbc8b9b7a6b351951f9dfc5d7f11995742ed558434114bd1d'){throw '下载的运行工具校验失败。'}
   Expand-Archive -LiteralPath $download -DestinationPath "$rt\uv" -Force
   $uv=(Get-ChildItem "$rt\uv" -Filter uv.exe -Recurse | Select-Object -First 1).FullName
   $env:UV_PYTHON_INSTALL_DIR=Join-Path $rt 'python';$env:UV_CACHE_DIR=Join-Path $rt 'cache'
   & $uv venv --seed --python 3.12 $venv
   if($LASTEXITCODE){throw '准备 Python 3.12 失败。'}
  }
 }
 $req=Join-Path $Root 'akazure\requirements.txt';$marker=Join-Path $rt ('ready-'+(Digest $req))
 if(!$Uninstall -and !(Test-Path $marker)){
  & $python -m pip --disable-pip-version-check install --prefer-binary -r $req
  if($LASTEXITCODE){throw '安装转换组件失败，请检查网络后重试。'}
  [IO.File]::WriteAllText($marker,'ok')
 }
 $argsList=@("$Root\akazure\setup.py",$GameData)
 if($Uninstall){$argsList+='--uninstall'}else{$argsList+=@('--pmx',$Model)}
 & $python @argsList
 exit $LASTEXITCODE
}catch{Write-Host $_.Exception.Message -ForegroundColor Red;exit 1}


