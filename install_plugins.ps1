$folders = Get-ChildItem -Directory
foreach ($folder in $folders) {
    Write-Host "Checking $($folder.Name)..."
    Set-Location $folder.FullName
    
    if (Test-Path "package.json") {
        Write-Host "--> Running npm install in $($folder.Name)"
        npm install
    }
    
    if ((Test-Path "pyproject.toml") -or (Test-Path "setup.py") -or (Test-Path "requirements.txt")) {
        Write-Host "--> Running python -m pip install -e . in $($folder.Name)"
        python -m pip install -e .
        if (Test-Path "requirements.txt") {
            python -m pip install -r requirements.txt
        }
    }
    
    Set-Location ..
}
Write-Host "Installation Complete."
