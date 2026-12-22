# 中文语音资源

`zh-CN/*.wav` 是 0.4.0 演示使用的离线普通话提示音，由 Ubuntu 提供的
eSpeak NG `cmn` 语音数据生成。运行时不需要联网，也不调用在线语音服务。

重新生成：

```bash
python3 scripts/generate_voice_assets.py
```

短语白名单和文件名由 `mower_voice/events.py` 统一维护。eSpeak NG 及其语音
数据遵循其发行包所附许可证；本仓库仅提交由短语生成的 WAV 演示资源。

当前包含 18 条固定短语，0.4.0 新增持久阻塞重规划播报。
