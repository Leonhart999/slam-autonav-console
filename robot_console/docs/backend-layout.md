# Backend module guide

`robot_console/server.py:create_app` builds one application. Keep shared state scoped to that
application. New HTTP handlers should translate inputs, errors and responses, then delegate to
the service that owns the operation. Do not move business logic into the compatibility entry
points `plugins.py` or `settings.py`.

## Where to make a change

| Change | HTTP entry | Implementation in `robot_console/` |
| --- | --- | --- |
| Console commands, shutdown, restart | `control_routes.py` | `console_control.py`, `stopping.py` |
| Start, stop or inspect a stack | `control_routes.py` | `stack_service.py`, `process_manager.py` |
| Mapping presets, waypoint speed, save requests | `control_routes.py` | `mapping_service.py`, `map_library.py` |
| Navigation, maps, missions | `nav_routes.py` | `nav_service.py`, `nav_goals.py`, `nav_runtime.py`, `nav_mission.py` |
| Simulation switch on the navigation page | `nav_routes.py` | `simulation_service.py` |
| Plugin management and job routes | `plugin_routes.py` | `plugin_runtime.py`, `plugin_context.py`, `plugin_api.py` |
| Plugin validation and saved settings | `plugin_routes.py` | `plugin_manifest.py`, `plugin_state.py`, `plugin_common.py` |
| Package install, dependencies and workers | `plugin_routes.py` | `plugin_market.py`, `plugin_envs.py`, `plugin_jobs.py` |
| Local configuration and import/export | `settings_routes.py` | `settings_local.py`, `settings_validation.py`, `settings_store.py` |
| Host and disk information | `settings_routes.py` | `settings_host.py` |
| Probes, proxy transport and release checks | `settings_routes.py` | `settings_network.py`, `settings_proxy.py`, `settings_updates.py` |

## Contracts worth preserving

- Register core API routes before plugin routes, then mount the static site last. Register a
  plugin's own handlers before its generic job handlers. Keep plugin API v1 stable; see
  [the plugin guide](plugins.md). A plugin venv isolates dependencies, not permissions.
- The mapping and navigation runners, manual controls and playback share one `BatchGate`.
  Recheck admission at dispatch. A stale callback must not stop a newer stack generation.
  `NavigationRuntime` follows the process, not requests to the status endpoint.
- Keep one waypoint state for launch arguments, live updates and the WebSocket snapshot.
  Changes to a saved waypoint list and navigation batches use the same goal validation.
- The local settings service reads fresh defaults and overrides under the write lock. Keep
  startup values separate: saving a setting does not reconfigure a running service.
  Read back rendered YAML before committing. Display paths are not filesystem paths.
- Keep the plugin market's version ordering separate from the console release parser.
  Tests can inject a clock, fetch function or probe; they must not need external services.
- When adding a backend error, keep the `{code, params}` response and both translations.
  Run `python3 tools/check_i18n.py` from the repository root.

## Verification

Source ROS Humble and the workspace setup. From the repository root, use an unused ROS domain
and the console venv. The integration tests use temporary directories and in-process HTTP:

```sh
export ROS_LOCALHOST_ONLY=1
~/venvs/console/bin/python -m pytest -p no:anyio -q tests/test_app_composition.py tests/test_*_split.py
~/venvs/console/bin/python -m pytest -p no:anyio -q tests
```

The package currently lists only `robot_console` in `setup.py`. Keep new modules in that
package, or update package discovery and check an installed build before introducing subpackages.
