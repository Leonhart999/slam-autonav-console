# SLAM and AutoNav Console v0.7.0

## Highlights

- **Live waypoint speed control.** On the Mapping page, set the speed limit before starting an automated route or adjust it while the simulation runs. The default is 0.5 m/s. Batch runs reset to the configured default so a manual adjustment does not carry over to an experiment.
- **More reliable stops and recordings.** Canceling a batch blocks pending launches. Navigation sessions close when their processes exit, even with no browser open. A saved map remains available if attaching it to a run fails, and the console reports the warning separately.
- **Plugin updates take effect on restart.** The backend, interface and workers keep using the same version until then. A job can report a history write failure without losing its actual completion status.
- **Backend maintenance.** Mapping, navigation and simulation now have separate services. Plugin management and settings keep their existing entry points. See the [module guide](https://github.com/Leonhart999/slam-autonav-console/blob/v0.7.0/robot_console/docs/backend-layout.md).

## Upgrade from v0.6.4

**Check your plugins.** Only the AI assistant and Hello example are bundled. If you relied on a bundled copy of Bag converter, Dynamic object removal, Ground segmentation or Eye-care UI, install it from **Plugins → Plugin market**, enable it and restart the console.

Update both `robot_console` and `sim_robot` for live speed control. From an updated source checkout, run `bash robot_console/install/install.sh` and restart the console. The installer rebuilds the web interface when its inputs change.

## Windows x64

[Download the installer](https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.7.0/SLAM-AutoNav-Console-Setup-0.7.0-x64.exe) · [Standalone launcher](https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.7.0/SLAM-AutoNav-Console.exe) · [SHA-256 checksums](https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.7.0/SHA256SUMS.txt)

Optional installer mirrors: [ghfast.top](https://ghfast.top/https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.7.0/SLAM-AutoNav-Console-Setup-0.7.0-x64.exe) · [gh-proxy.com](https://gh-proxy.com/https://github.com/Leonhart999/slam-autonav-console/releases/download/v0.7.0/SLAM-AutoNav-Console-Setup-0.7.0-x64.exe). Verify downloads against the official checksums above.

The Windows installer sets up WSL2 and Ubuntu 22.04 and fetches the default branch. For a reproducible v0.7.0 source checkout, use `git clone --branch v0.7.0 --depth 1 https://github.com/Leonhart999/slam-autonav-console.git` instead.

[Full changelog](https://github.com/Leonhart999/slam-autonav-console/blob/v0.7.0/CHANGELOG.md) · [Compare with v0.6.4](https://github.com/Leonhart999/slam-autonav-console/compare/v0.6.4...v0.7.0)
