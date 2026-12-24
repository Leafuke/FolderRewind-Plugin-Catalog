# FolderRewind Official Plugin Catalog

This repository is the source of truth for the FolderRewind official catalog. CI validates the referenced `.frplugin`, regenerates `public/catalog.v1.json`, and publishes the index and icons to GitHub Pages.

Entries in `source/` can override the manifest's displayName (name), author, description and localizedDescription. Keep high-resolution originals in `artwork/` and publish square PNGs at `public/icons/<pluginId>.png` (256 px recommended, maximum 512 px and 512 KiB). The builder derives the optional icon path and digest from the file next to the output index.

The catalog records provenance and curation status but is not a process sandbox or publisher-signature system. A release URL must identify one immutable `.frplugin` and include its exact SHA-256.

After publishing the plugins, run **Validate and publish catalog** on `main` with `refresh_official` enabled. This checks the latest stable MineRewind and TextRewind packages and their checksum files, updates their versions and minimum API levels, then validates and deploys the catalog. Ordinary pushes keep the release URLs recorded in `source/`.

Local candidate verification:

```powershell
dotnet run --project tools/Catalog.Build -- --source source --output public/catalog.v1.json --package com.folderrewind.minerewind=../../FolderRewind-Plugin-Minecraft/artifacts/MineRewind-1.9.1.frplugin
```
