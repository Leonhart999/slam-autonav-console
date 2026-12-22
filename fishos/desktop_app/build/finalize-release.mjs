import { createHash } from 'node:crypto'
import { copyFile, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { execFileSync } from 'node:child_process'

const { version } = JSON.parse(await readFile('package.json', 'utf8'))
const packageName = `fanmao-desktop_${version}_amd64.deb`
const notesName = `V${version}.md`
await copyFile(join('releases', notesName), join('dist', notesName))
const provenance = {
  version,
  sourceCommit: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
  dirty: execFileSync('git', ['status', '--porcelain'], { encoding: 'utf8' }).trim().length > 0,
  interfaces: JSON.parse(await readFile('../dependencies/interfaces.lock.json', 'utf8')),
  compatibility: JSON.parse(await readFile('../dependencies/compatibility.json', 'utf8')),
  bundledResources: JSON.parse(await readFile('../vendor/sources.lock.json', 'utf8')),
}
await writeFile(join('dist', 'runtime-manifest.json'), JSON.stringify(provenance, null, 2) + '\n')
const lines = []
for (const name of [packageName, notesName, 'runtime-manifest.json']) {
  const hash = createHash('sha256')
    .update(await readFile(join('dist', name)))
    .digest('hex')
  lines.push(`${hash}  ${name}`)
}
await writeFile(join('dist', 'SHA256SUMS'), `${lines.join('\n')}\n`)
console.log(`Ubuntu amd64 release: dist/${packageName}; notes: dist/${notesName}`)
