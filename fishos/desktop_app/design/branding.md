# fanmao_bot 品牌与图标

客户端从 V0.4.0 起显示名称为 **fanmao_bot**，用于侧栏、窗口、页面标题、Ubuntu 启动器和软件包描述。

图标保留原有黑猫与蓝色围巾，以眼镜、深灰马甲、管理员工牌和带勾选标记的任务板表现机器人管理员角色。使用浅米色背景，不在图标中加入文字，便于小尺寸显示。PNG 资源位于 `../src/renderer/public/fanmao-logo.png`，Electron 窗口、侧栏和 favicon 共用；electron-builder 从同一资源生成 Ubuntu 启动器的不同尺寸图标。

设计生成方式：内置 image_gen 图像工具，参考原猫咪 Logo，生成管理员形象后整理为干净的不透明方形底图。侧栏以 CSS 圆角显示。构建时通过 electron-builder 的图标工具生成标准尺寸安装资源，不改变母版形象。

Ubuntu 图标由 `build/prepare-icons.mjs` 在打包前生成 16、24、32、48、64、128、256、512 像素版本；`linux.icon` 指向生成目录。不能直接将 1254 像素母版作为唯一 Linux 图标，否则安装到主题未声明的 `1254x1254/apps` 目录后，GNOME 可能无法解析它。安装和卸载钩子保留 electron-builder 的启动器、沙箱等流程，并更新图标缓存。

## 兼容标识

保留 `cn.fanmao.desktop` 应用 ID、`fanmao-desktop` 软件包名、`fanmao` 启动命令、`fanmao.desktop` 启动器标识和 `fishos-desktop` 用户配置目录。地图、路线、任务和巡检数据目录不迁移。Ubuntu 安装资源目录随产品名称更新为 `/opt/fanmao_bot`；脚本以实际安装资源路径运行。

## 初始设计提示词

Use case: logo-brand. Asset type: production desktop application icon for 凡猫ROSBot, an industrial ROS robot manager. Input image 1 is the identity reference: preserve the recognizable black cat, pointed ears and vivid blue scarf. Redesign this mascot as a calm, capable administrator / operations manager, wearing simple small charcoal business vest, clear round glasses, a small blank ID badge and holding one compact clipboard with a single cyan check mark. No helmet, no crown, no superhero pose. Three-quarter front-facing head and upper torso, handsome mature cat face with readable warm eyes, blue scarf clearly visible, confident approachable expression. Clean contemporary vector-like illustration with bold silhouettes, restrained gentle dimensional shading, thick readable contours, minimal details for 32px and 48px icon readability. Center the cat filling most of a single light ivory rounded-square app tile; transparent exterior corners, generous 8 percent safe padding. Black/charcoal cat, electric cyan-blue scarf, subtle teal clipboard accent; crisp smooth finish. Exactly one finished square icon, no sheet of variants. Do not inherit the reference background speckles or white noise. No words, letters, brand text, watermark, decorative gadgets, environment, or long cape. Keep the cat as the main subject and the blue scarf identity.

## 最终底图整理提示词

Finalize the supplied black cat administrator app icon. Preserve the cat manager exactly, including face, spectacles, blue scarf, vest, ID badge and clipboard. Replace ALL of the background with a perfectly clean, flat, opaque light ivory (#f8f7f3) square background covering every pixel to all four edges. NO transparency, NO separate rounded tile, NO white flecks, NO speckles, NO frayed or distressed perimeter, NO dark outside area. The entire background must be one continuous smooth light ivory color. Cat composition unchanged, centered. Clean square production app icon, no text.
