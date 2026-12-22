// Native Electron decoding through the production media protocol; synthetic frames only.
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { spawnSync } from 'node:child_process'
import { mkdtemp, writeFile, readFile, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { test } from 'node:test'
import { _electron } from 'playwright'
import ts from 'typescript'
import { installTaskFixture } from './task-fixture.mjs'
const require = createRequire(import.meta.url)
test(
  'Electron historical video decode, receipt-time seeking, gap hiding and shared controls',
  { timeout: 60000 },
  async () => {
    const directory = await mkdtemp(join(tmpdir(), 'fanmao-media-native-'))
    let app
    try {
      for (const [name, color] of [
        ['segment-00001.mp4', 'red'],
        ['segment-00002.mp4', 'blue'],
      ]) {
        const result = spawnSync(process.env.FANMAO_FFMPEG || 'ffmpeg', [
          '-v',
          'error',
          '-y',
          '-f',
          'lavfi',
          '-i',
          `color=c=${color}:s=64x48:r=12`,
          '-t',
          '3',
          '-c:v',
          'libx264',
          '-threads',
          '1',
          '-pix_fmt',
          'yuv420p',
          join(directory, name),
        ])
        assert.equal(result.status, 0, result.stderr.toString())
      }
      const code = ts.transpileModule(await readFile('src/main/video-protocol.ts', 'utf8'), {
        compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
      }).outputText
      await writeFile(join(directory, 'protocol.js'), code)
      const start = 1700000000000
      const id = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
      const video = {
        fps: 12,
        message: '模拟视频',
        segments: [0, 1].map((n) => ({
          file: `segment-0000${n + 1}.mp4`,
          url: `fanmao-video://recording/${id}/segment-0000${n + 1}.mp4`,
          times: Array.from({ length: 36 }, (_, i) => start + n * 6000 + i * 100),
        })),
      }
      await writeFile(
        join(directory, 'preload.js'),
        `(${installTaskFixture.toString()})();
const record={id:${JSON.stringify(id)},name:'视频同步测试',createdAt:${start},taskId:null,status:'complete',duration:10,size:1000,error:'',events:[],video:{status:'complete',frames:72,size:1000,message:''}};
window.desktop.getAppInfo=async()=>({name:'fanmao_bot',version:'0.6.2',platform:'linux'});
window.desktop.getBagState=async()=>({enabled:true,videoEnabled:true,active:null,records:[record]});
window.desktop.readBag=async()=>({startedAt:${start},duration:10,frames:Array.from({length:21},(_,i)=>({time:i*.5,pose:null,path:[],scan:[],linear:0,angular:0})),map:null,warnings:[],topics:[],video:${JSON.stringify(video)}});
`,
      )
      await writeFile(
        join(directory, 'main.cjs'),
        `const {app,BrowserWindow,protocol,session}=require('electron');
const {createVideoResponse}=require('./protocol.js');
app.setPath('userData',${JSON.stringify(join(directory, 'profile'))});
protocol.registerSchemesAsPrivileged([{scheme:'fanmao-video',privileges:{standard:true,secure:true,stream:true,supportFetchAPI:true,corsEnabled:true}}]);
app.whenReady().then(()=>{
protocol.handle('fanmao-video',request=>createVideoResponse(request,async(_id,file)=>require('node:path').join(${JSON.stringify(directory)},file)));
session.defaultSession.webRequest.onHeadersReceived((details,cb)=>cb({responseHeaders:{...details.responseHeaders,'Content-Security-Policy':["default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self' fanmao-video:; object-src 'none'"]}}));
const win=new BrowserWindow({width:1536,height:1024,webPreferences:{preload:${JSON.stringify(join(directory, 'preload.js'))},contextIsolation:false,sandbox:false,nodeIntegration:false}});
win.loadFile(${JSON.stringify(resolve('out/renderer/index.html'))});
});app.on('window-all-closed',()=>app.quit());`,
      )
      app = await _electron.launch({
        executablePath: require('electron'),
        args: [join(directory, 'main.cjs')],
      })
      const page = await app.firstWindow()
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      await page.getByRole('button', { name: '运行诊断', exact: true }).click()
      await page.getByRole('tab', { name: '录制与回放' }).click()
      await page.getByRole('button', { name: /视频同步测试/ }).click()
      const pixel = async () =>
        page.locator('.bag-video video').evaluate((v) => {
          const c = document.createElement('canvas')
          c.width = 1
          c.height = 1
          c.getContext('2d').drawImage(v, 0, 0, 1, 1)
          return Array.from(c.getContext('2d').getImageData(0, 0, 1, 1).data)
        })
      await page.waitForFunction(() => document.querySelector('.bag-video video')?.readyState >= 2)
      await page.getByLabel('跳转秒数').fill('1')
      await page.waitForTimeout(400)
      assert.ok((await pixel())[0] > 200)
      assert.ok(
        await page
          .locator('.bag-video video')
          .evaluate((v) => Math.abs(v.currentTime - 10 / 12) < 0.15),
      )
      await page.getByLabel('跳转秒数').fill('5')
      await page.getByText('此时段无视频画面', { exact: true }).waitFor()
      assert.equal(await page.locator('.bag-video video').count(), 0)
      await page.getByLabel('跳转秒数').fill('6.5')
      await page.waitForFunction(() => document.querySelector('.bag-video video')?.readyState >= 2)
      await page.waitForTimeout(300)
      assert.ok((await pixel())[2] > 200)
      await page.getByRole('button', { name: '播放', exact: true }).click()
      await page.waitForTimeout(450)
      await page.getByRole('button', { name: '暂停', exact: true }).click()
      assert.ok(Number(await page.getByLabel('跳转秒数').inputValue()) > 6.6)
      assert.deepEqual(errors, [])
      await page.screenshot({ path: 'design/bag-video-replay-v0.6.2-native.png' })
    } finally {
      await app?.close()
      await rm(directory, { recursive: true, force: true })
    }
  },
)
