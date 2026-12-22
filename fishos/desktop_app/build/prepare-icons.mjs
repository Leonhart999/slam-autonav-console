import { mkdir, readFile, readdir, rename, rm } from 'node:fs/promises'
import { join } from 'node:path'
import { runIconsTool } from 'app-builder-lib/out/toolsets/icons.js'

// A single PNG is copied verbatim by the Linux packager. Build a standard
// hicolor icon set instead, preserving the master artwork in renderer/public.
export default async function prepareIcons({ packager }) {
  const root = packager.projectDir
  const output = join(root, 'build/icons')
  await rm(output, { recursive: true, force: true })
  await mkdir(output, { recursive: true })
  await runIconsTool({
    inputFile: join(root, 'src/renderer/public/fanmao-logo.png'),
    outputFormat: 'set',
    outDir: output,
  })
  const sizes = [16, 24, 32, 48, 64, 128, 256, 512]
  for (const file of await readdir(output)) {
    const match = /^(\d+)x\d+\.png$/.exec(file)
    if (!match || !sizes.includes(Number(match[1]))) {
      await rm(join(output, file))
      continue
    }
    await rename(join(output, file), join(output, `${match[1]}.png`))
  }
  for (const size of sizes) {
    const data = await readFile(join(output, `${size}.png`))
    if (data.readUInt32BE(16) !== size || data.readUInt32BE(20) !== size)
      throw new Error(`Invalid Ubuntu launcher icon dimensions: ${size}`)
  }
}
