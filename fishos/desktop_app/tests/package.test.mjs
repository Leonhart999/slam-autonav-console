// Actual DEB: environment bootstrap, offline Electron and isolated ROS startup.
// Never installs a system package, connects devices, or sends movement requests.
import assert from 'node:assert/strict'
import { execFileSync, spawn } from 'node:child_process'
import { access, copyFile, mkdtemp, mkdir, readFile, writeFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { createInterface } from 'node:readline'
import { test } from 'node:test'
import { _electron } from 'playwright'

async function within(promise, milliseconds, message) {
  let timer
  try {
    return await Promise.race([
      promise,
      new Promise((_, reject) => {
        timer = setTimeout(() => reject(new Error(message())), milliseconds)
      }),
    ])
  } finally {
    clearTimeout(timer)
  }
}

async function verifyPackagedSupervisor(runtime, directory) {
  const workspace = join(directory, 'isolated-ros')
  const socketPath = join(directory, 'packaged-camera.sock')
  await mkdir(join(workspace, 'bin'), { recursive: true })
  // Build interfaces from the actual DEB payload. Nothing may be supplied by a
  // developer workspace or a previously installed user overlay.
  const interfaceRoot = join(directory, 'interfaces/install')
  await writeFile(join(workspace, 'bin/env.sh'), 'source /opt/ros/humble/setup.bash\n')
  const env = { ...process.env }
  for (const key of Object.keys(env))
    if (
      /^(ROS_|RMW_|AMENT_|COLCON_|CMAKE_|FANMAO_|FISHBOT_|FASTRTPS_|FASTDDS_|CYCLONEDDS_|PYTHONPATH$|LD_LIBRARY_PATH$)/.test(
        key,
      )
    )
      delete env[key]
  Object.assign(env, {
    FANMAO_INTERFACE_INSTALL: interfaceRoot,
    FANMAO_INTERFACE_CACHE: join(directory, 'interfaces/cache'),
    COLCON_HOME: join(directory, 'colcon-home'),
    COLCON_DEFAULTS_FILE: join(directory, 'colcon-defaults.yaml'),
    FISHBOT_DESKTOP_WS: workspace,
    FISHBOT_AGENT_PORT: '18888',
    ROS_DOMAIN_ID: '188',
    ROS_LOCALHOST_ONLY: '1',
    ROS_LOG_DIR: join(directory, 'ros-log'),
    FANMAO_CAMERA_SOCKET: socketPath,
    FANMAO_DATA_DIR: join(directory, 'inspection-data'),
    FANMAO_TASKS_FILE: join(directory, 'tasks.json'),
    FANMAO_INCIDENTS_FILE: join(directory, 'incidents.json'),
    RCUTILS_LOGGING_USE_STDOUT: '0',
    PYTHONUNBUFFERED: '1',
  })
  await writeFile(env.COLCON_DEFAULTS_FILE, '{}\n')
  execFileSync('bash', [join(runtime, 'tools/build-interfaces.sh')], {
    cwd: directory,
    env,
    timeout: 60000,
  })
  const child = spawn('bash', [join(runtime, 'tools/run-backend.sh'), '--observe-services'], {
    cwd: directory,
    env,
    detached: true,
    stdio: ['pipe', 'pipe', 'pipe'],
  })
  let stderr = ''
  child.stderr.on('data', (chunk) => {
    stderr = (stderr + chunk.toString()).slice(-24000)
  })
  child.stdin.on('error', () => {})
  const exited = new Promise((done) =>
    child.once('close', (code, signal) => done({ code, signal })),
  )
  const output = createInterface({ input: child.stdout })
  const ready = new Promise((done, reject) => {
    child.once('error', reject)
    child.once('exit', (code, signal) =>
      reject(new Error(`Packaged supervisor exited before ready (${code ?? signal}): ${stderr}`)),
    )
    output.on('line', (line) => {
      try {
        const message = JSON.parse(line)
        if (message.type === 'state' && message.state.bridge === 'ready') done(message.state)
      } catch (error) {
        reject(error)
      }
    })
  })
  try {
    const state = await within(ready, 15000, () => `Packaged supervisor not ready: ${stderr}`)
    assert.equal(state.connected, false)
    assert.equal(state.config.workspace, workspace)
    assert.equal(state.config.domainId, 188)
    assert.equal(state.config.robotIp, '')
    assert.equal(state.config.cameraIp, '')
    assert.equal(state.armed, false)
    await access(socketPath)
    // No command is sent; closing the desktop pipe must stop both bridge and
    // shared camera service through the packaged supervisor's normal shutdown.
    child.stdin.end()
    assert.deepEqual(
      await within(exited, 15000, () => `Packaged supervisor did not stop on EOF: ${stderr}`),
      { code: 0, signal: null },
    )
    await assert.rejects(access(socketPath), { code: 'ENOENT' })
  } finally {
    child.stdin.end()
    if (child.exitCode === null && child.signalCode === null) {
      child.kill('SIGTERM')
      try {
        await within(exited, 25000, () => 'Packaged supervisor cleanup timed out')
      } catch {
        if (child.pid) process.kill(-child.pid, 'SIGKILL')
        await exited
      }
    }
    output.close()
  }
}

test(
  'Ubuntu DEB bootstrap, offline region editing and isolated packaged supervisor lifecycle',
  { timeout: 120000 },
  async () => {
    const { version, productName } = JSON.parse(await readFile('package.json', 'utf8'))
    const archive =
      process.env.FANMAO_PACKAGE_FILE || resolve('dist', `fanmao-desktop_${version}_amd64.deb`)
    assert.equal(execFileSync('dpkg-deb', ['-f', archive, 'Version']).toString().trim(), version)
    assert.equal(
      execFileSync('dpkg-deb', ['-f', archive, 'Architecture']).toString().trim(),
      'amd64',
    )
    const depends = execFileSync('dpkg-deb', ['-f', archive, 'Depends']).toString()
    assert.ok(depends.includes('python3-yaml') && depends.includes('python3-pil'))
    const dependencyNames = depends
      .split(/[,|]/)
      .map((dependency) => dependency.trim().split(/\s+/)[0])
    assert.ok(dependencyNames.includes('xterm'), 'Fresh Ubuntu needs an installation terminal')
    assert.ok(dependencyNames.includes('sudo'), 'System dependencies require explicit sudo')
    assert.ok(
      !dependencyNames.some((dependency) => dependency.startsWith('ros-humble-')),
      'The desktop DEB must install before a ROS software source is configured',
    )
    const dir = await mkdtemp(join(tmpdir(), 'fanmao-deb-test-'))
    let app
    try {
      const extracted = join(dir, 'extracted')
      execFileSync('dpkg-deb', ['-x', archive, extracted])
      const install = join(extracted, 'opt', productName)
      const runtime = join(install, 'resources/runtime')
      for (const path of [
        'tools/run-backend.sh',
        'tools/check-desktop-environment.py',
        'tools/vendor-bundle.py',
        'tools/build-interfaces.sh',
        'tools/build-robot.sh',
        'tools/check-interfaces.py',
        'tools/runtime-env.sh',
        'tools/run-region-store.sh',
        'dependencies/interfaces.lock.json',
        'dependencies/compatibility.json',
        'dependencies/sources.repos',
        'dependencies/patches/ydlidar-humble-miniv1.patch',
        'dependencies/patches/ydlidar-reconnect-path.patch',
        'robot_ws/src/fishbot_interfaces/CMakeLists.txt',
        'robot_ws/src/fishbot_interfaces/package.xml',
        'robot_ws/src/fishbot_interfaces/srv/FishBotConfig.srv',
        'robot_ws/src/fanmao_interfaces/CMakeLists.txt',
        'robot_ws/src/fanmao_interfaces/package.xml',
        'robot_ws/src/fanmao_interfaces/srv/CapturePhoto.srv',
        'robot_ws/src/fanmao_camera/fanmao_camera/hub.py',
        'robot_ws/src/fanmao_inspection/fanmao_inspection/route.py',
        'robot_ws/src/fanmao_bringup/fanmao_bringup/supervisor.py',
        'robot_ws/src/fanmao_device/fanmao_device/bridge.py',
        'robot_ws/src/fanmao_navigation/fanmao_navigation/region_store.py',
        'desktop_app/ros/build-interfaces.sh',
        'desktop_app/ros/fishbot_interfaces/srv/FishBotConfig.srv',
        'scripts/install-desktop-environment.sh',
        'scripts/install_ros2_humble.sh',
        'scripts/install-fishbot.sh',
        'scripts/install-lidar-native.sh',
        'scripts/runtime/bundled-rosdep.sh',
        'scripts/install-cartographer-user.sh',
        'scripts/start-navigation.sh',
        'scripts/navigation/exact_goal_planner/test_exact_goal.cpp',
        'scripts/navigation/exact_goal_planner/LICENSE',
        'config/fishbot-navigation.yaml',
        'vendor/SHA256SUMS',
        'vendor/sources.lock.json',
        'docs/ROS2-Humble-自动安装说明.md',
        'docs/安装脚本与源码说明.md',
      ])
        await access(join(runtime, path))
      const sourceLock = JSON.parse(
        await readFile(join(runtime, 'vendor/sources.lock.json'), 'utf8'),
      )
      for (const source of sourceLock.sources) await access(join(runtime, 'vendor', source.archive))
      execFileSync('sha256sum', ['--check', '--strict', 'SHA256SUMS'], {
        cwd: join(runtime, 'vendor'),
      })
      await assert.rejects(access(join(runtime, 'desktop_app/backend')), { code: 'ENOENT' })
      for (const name of [
        'fanmao_device',
        'fanmao_navigation',
        'fanmao_inspection',
        'fanmao_camera',
      ])
        await assert.rejects(access(join(runtime, 'robot_ws/src', name, 'test')), {
          code: 'ENOENT',
        })
      await access(join(install, `resources/releases/V${version}.md`))
      const desktopFile = await readFile(
        join(extracted, 'usr/share/applications/fanmao.desktop'),
        'utf8',
      )
      assert.ok(desktopFile.includes(`Name=${productName}\n`))
      const launcherCommand = desktopFile.split('\n').find((line) => line.startsWith('Exec='))
      assert.ok(
        [`Exec=/opt/${productName}/fanmao %U`, `Exec="/opt/${productName}/fanmao" %U`].includes(
          launcherCommand,
        ),
      )
      assert.ok(desktopFile.includes('StartupWMClass=fanmao'))
      for (const size of [16, 24, 32, 48, 64, 128, 256, 512]) {
        const png = await readFile(
          join(extracted, `usr/share/icons/hicolor/${size}x${size}/apps/fanmao.png`),
        )
        assert.equal(png.readUInt32BE(16), size)
        assert.equal(png.readUInt32BE(20), size)
      }
      // Use an isolated theme, so an existing user/system icon cannot hide a
      // broken package. The index is provided by Ubuntu's hicolor theme.
      const theme = join(extracted, 'usr/share/icons/hicolor')
      await copyFile('/usr/share/icons/hicolor/index.theme', join(theme, 'index.theme'))
      execFileSync('/usr/bin/python3', [
        '-c',
        `import gi, sys
from pathlib import Path
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk
Gtk.init([])
theme = Gtk.IconTheme.new()
theme.set_search_path([sys.argv[1]])
theme.set_custom_theme('hicolor')
for size in (32, 48, 64, 128):
    icon = theme.lookup_icon('fanmao', size, 0)
    assert icon is not None, f'Cannot resolve packaged icon at {size}px'
    assert Path(icon.get_filename()).is_relative_to(Path(sys.argv[1]))
    icon.load_icon()
`,
        join(extracted, 'usr/share/icons'),
      ])
      const control = join(dir, 'control')
      execFileSync('dpkg-deb', ['-e', archive, control])
      for (const hook of ['postinst', 'postrm']) {
        assert.ok((await readFile(join(control, hook), 'utf8')).includes('gtk-update-icon-cache'))
        execFileSync('/bin/bash', ['-n', join(control, hook)])
      }
      assert.ok(!desktopFile.includes('--no-sandbox'))
      const maps = join(dir, 'maps')
      await mkdir(maps)
      const mapPath = join(maps, 'package-test.yaml')
      await writeFile(
        join(maps, 'package-test.pgm'),
        Buffer.concat([Buffer.from('P5\n20 20\n255\n'), Buffer.alloc(400, 254)]),
      )
      await writeFile(
        mapPath,
        'image: package-test.pgm\nresolution: 0.05\norigin: [0, 0, 0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\nmode: trinary\n',
      )
      app = await _electron.launch({
        executablePath: join(install, 'fanmao'),
        env: {
          ...process.env,
          ELECTRON_RENDERER_URL: '',
          XDG_CONFIG_HOME: join(dir, 'profile'),
          FANMAO_MAPS_DIR: maps,
          FISHBOT_DESKTOP_WS: join(dir, 'missing-ros'),
          FANMAO_INTERFACE_INSTALL: join(dir, 'missing-interfaces'),
          FANMAO_INTERFACE_CACHE: join(dir, 'interface-cache'),
        },
      })
      const page = await app.firstWindow()
      const errors = []
      page.on('pageerror', (error) => errors.push(error.message))
      const metadata = await app.evaluate(({ app, BrowserWindow }) => ({
        packaged: app.isPackaged,
        version: app.getVersion(),
        sandbox: BrowserWindow.getAllWindows()[0].webContents.getLastWebPreferences().sandbox,
      }))
      assert.deepEqual(metadata, { packaged: true, version, sandbox: true })
      const info = await page.evaluate(() => window.desktop.getAppInfo())
      assert.equal(info.version, version)
      assert.equal(info.name, productName)
      assert.equal(await page.title(), productName)
      const profile = await app.evaluate(({ app }) => app.getPath('userData'))
      assert.equal(profile, join(dir, 'profile/fishos-desktop'))
      await page.setViewportSize({ width: 960, height: 680 })
      const logo = page.getByRole('img', { name: 'fanmao_bot 猫咪管理员' })
      await logo.waitFor()
      assert.ok(await logo.evaluate((img) => img.complete && img.naturalWidth > 0))
      const brandFits = await page.locator('.desktop-brand').evaluate((brand) => {
        const label = brand.querySelector('p').getBoundingClientRect()
        return label.right <= brand.getBoundingClientRect().right
      })
      assert.ok(brandFits, 'The new display name must fit the sidebar at minimum window width')
      // A new user has no Agent workspace or generated interfaces. Checking from
      // the packaged preload must still work, without creating either directory.
      const environment = await page.evaluate(() => window.desktop.checkEnvironment())
      assert.equal(environment.workspace, join(dir, 'missing-ros'))
      for (const id of ['agent', 'interfaces'])
        assert.equal(environment.items.find((item) => item.id === id)?.status, 'missing')
      await assert.rejects(access(environment.workspace), { code: 'ENOENT' })
      await assert.rejects(access(join(dir, 'missing-interfaces')), { code: 'ENOENT' })
      assert.equal(
        (await page.evaluate(() => window.desktop.getEnvironmentInstallState())).status,
        'idle',
      )
      await page
        .getByRole('navigation')
        .getByRole('button', { name: '运行诊断', exact: true })
        .click()
      assert.equal(
        await page
          .getByRole('navigation')
          .getByRole('button', { name: '运行环境', exact: true })
          .count(),
        0,
      )
      await page.getByRole('tab', { name: '运行环境', exact: true }).click()
      await page.getByLabel('环境检查项目').waitFor()
      await page.getByText('底盘 micro-ROS Agent', { exact: true }).waitFor()
      await page.getByText('客户端自定义 ROS 接口', { exact: true }).waitFor()
      await page.waitForFunction(() => {
        const button = [...document.querySelectorAll('button')].find((element) =>
          element.textContent.includes('安装缺失环境'),
        )
        return button && !button.disabled
      })
      // Review only: never invoke the install IPC, sudo or apt in package tests.
      await page.getByRole('button', { name: '一键安装缺失环境', exact: true }).click()
      await page.getByLabel('安装计划').waitFor()
      await page.getByRole('button', { name: '取消', exact: true }).click()
      assert.equal(
        (await page.evaluate(() => window.desktop.getEnvironmentInstallState())).status,
        'idle',
      )
      // Launch and preload work from ASAR; the actual offline Python backend works
      // from extraResources, importing the canonical navigation package without ROS.
      const mapsResult = await page.evaluate(() => window.desktop.listRegionMaps())
      assert.ok(mapsResult.some((map) => map.path === mapPath))
      const document = await page.evaluate((path) => window.desktop.loadRegions(path), mapPath)
      assert.ok(document.mapRevision)
      await page.getByRole('navigation').getByRole('button', { name: '区域管理' }).click()
      await page.getByLabel('选择区域地图').selectOption(mapPath)
      await page.getByRole('img', { name: '区域编辑地图' }).waitFor()
      // The missing workspace must produce the intended diagnostic, not ENOENT for
      // an ASAR path or an absent backend script.
      await page.waitForFunction(
        async () => (await window.desktop.getRobotState()).bridge === 'error',
      )
      const state = await page.evaluate(() => window.desktop.getRobotState())
      assert.ok(state.logs.some((log) => log.message.includes('请先安装 FishBot')))
      await page.getByRole('navigation').getByRole('button', { name: '运行诊断' }).click()
      await page.getByRole('tab', { name: '设备诊断', exact: true }).click()
      await page.getByText('暂无导航失败记录', { exact: true }).waitFor()
      await page.getByRole('tab', { name: '底盘标定', exact: true }).click()
      await page.getByRole('heading', { name: '底盘标定助手', exact: true }).waitFor()
      assert.equal(
        await page.getByRole('button', { name: '开始采集', exact: true }).isDisabled(),
        true,
      )
      assert.equal(
        await page.getByRole('button', { name: '确认写入轮径', exact: true }).isDisabled(),
        true,
      )
      await page.getByText('请先连接底盘', { exact: true }).waitFor()
      assert.equal(errors.length, 0, errors.join('\n'))
      await app.close()
      app = undefined
      await verifyPackagedSupervisor(runtime, dir)
      console.log(
        `Verified Ubuntu DEB ${version}: environment bootstrap, sandbox, offline IPC, ROS-ready runtime and EOF cleanup`,
      )
    } finally {
      if (app) await app.close()
      await rm(dir, { recursive: true, force: true })
    }
  },
)
