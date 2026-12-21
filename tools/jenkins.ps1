# Local Jenkins on 127.0.0.1:8080 (no login, so never expose it), with the job created and started.
$ErrorActionPreference = "Stop"; $ProgressPreference = "SilentlyContinue"
$project = Split-Path $PSScriptRoot -Parent
$jh = "$env:USERPROFILE\webtours-jenkins"; New-Item -ItemType Directory -Force "$jh\plugins","$jh\jobs\webtours" | Out-Null
$java = (Get-ChildItem "C:\Program Files\Eclipse Adoptium\jdk-21*\bin\java.exe" | Select-Object -First 1).FullName
if (-not (Test-Path "$jh\jenkins.war")) { Invoke-WebRequest https://get.jenkins.io/war-stable/latest/jenkins.war -OutFile "$jh\jenkins.war" }
if (-not (Test-Path "$jh\jpm.jar")) {
  $rel = Invoke-RestMethod https://api.github.com/repos/jenkinsci/plugin-installation-manager-tool/releases/latest
  Invoke-WebRequest ($rel.assets | Where-Object name -like "*.jar").browser_download_url -OutFile "$jh\jpm.jar"
}
& $java -jar "$jh\jpm.jar" --war "$jh\jenkins.war" --plugin-download-directory "$jh\plugins" --plugins workflow-aggregator git junit
$url = ([Uri]$project).AbsoluteUri
@"
<?xml version='1.1' encoding='UTF-8'?>
<flow-definition>
  <definition class="org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition">
    <scm class="hudson.plugins.git.GitSCM">
      <configVersion>2</configVersion>
      <userRemoteConfigs><hudson.plugins.git.UserRemoteConfig><url>$url</url></hudson.plugins.git.UserRemoteConfig></userRemoteConfigs>
      <branches><hudson.plugins.git.BranchSpec><name>*/main</name></hudson.plugins.git.BranchSpec></branches>
    </scm>
    <scriptPath>Jenkinsfile</scriptPath>
  </definition>
</flow-definition>
"@ | Set-Content "$jh\jobs\webtours\config.xml" -Encoding UTF8
$env:JENKINS_HOME = $jh
Start-Process $java -ArgumentList "-Djenkins.install.runSetupWizard=false -Dhudson.plugins.git.GitSCM.ALLOW_LOCAL_CHECKOUT=true -jar `"$jh\jenkins.war`" --httpListenAddress=127.0.0.1 --httpPort=8080"
$base = "http://127.0.0.1:8080"
foreach ($i in 1..60) { try { $c = Invoke-RestMethod "$base/crumbIssuer/api/json" -SessionVariable s; break } catch { Start-Sleep 5 } }
Invoke-WebRequest "$base/job/webtours/build" -Method Post -WebSession $s -Headers @{ $c.crumbRequestField = $c.crumb } -UseBasicParsing | Out-Null
Start-Process "$base/job/webtours/"
