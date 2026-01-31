# Qwen3-ASR WebUI 二次开发记录

## 项目概述
本文档记录了对 Qwen3-ASR WebUI 的所有二次开发、优化和修复工作，方便后续维护和回溯。

---

## 一、界面重新设计（2026-01-31）

### 1.1 整体布局优化

**原始设计问题：**
- 3列布局（scale 3:4:3）使界面显得分散
- 缺乏视觉分组，相关控件没有被组织在一起
- 头部过于花哨，动画渐变分散注意力
- 间距不一致
- 模型选择器位置尴尬
- 使用说明在底部，看起来像事后添加

**新设计方案：**
- **双 Tab 卡片式布局**
  - Tab 1: 🎤 语音识别（主要功能）
  - Tab 2: ⚙️ 模型管理（模型切换和系统信息）
- **卡片式设计**：用视觉卡片分组相关元素
- **两列主布局**：左侧输入，右侧输出（更自然的流程）
- **可折叠区域**：时间戳数据和使用说明放入可折叠区域
- **专业头部**：简洁渐变，无动画
- **清晰的视觉层次**：主要操作按钮突出显示

**修改文件：**
- `qwen_asr/cli/webui/components.py`
- `qwen_asr/cli/webui/theme.py`

### 1.2 头部设计

**变更内容：**
- 背景：蓝紫色渐变 `linear-gradient(135deg, #667eea 0%, #764ba2 50%, #6B73FF 100%)`
- 布局：居中显示，图标和主标题在同一行
- 结构：
  ```
  [图标] Qwen3-ASR 语音识别系统
  多语言语音识别 · 支持52种语言
  ─────────────────────────────
  webUI二次开发 by 科哥
  微信：312088415 公众号：科哥玩AI
  ```

**技术实现：**
- 使用 flexbox 实现居中和水平排列
- 移除了原有的动画效果（`@keyframes shine`）
- 添加阴影效果增强立体感

### 1.3 Tab 页面设计

**Tab 1: 语音识别**
- 左侧：音频输入卡片
  - 音频上传/麦克风录音
  - 语言选择下拉框
  - 时间戳复选框（如果启用对齐器）
  - 🎯 开始识别按钮（主要操作，大号按钮）
- 右侧：识别结果卡片
  - 检测到的语言
  - 识别结果文本框（12行）
  - 📍 时间戳数据（可折叠）
- 底部：时间戳可视化区域（全宽）
- 📖 使用说明（可折叠）

**Tab 2: 模型管理**
- 左侧：模型切换卡片
  - 模型下拉选择器
  - 🔄 切换模型按钮
  - 切换状态显示
- 右侧：系统信息卡片
  - 推理后端
  - ASR 模型
  - 时间戳对齐器
  - 模型加载状态（✅ 已加载 / ⏳ 未加载）
  - 🔄 刷新状态按钮
- 说明文字

---

## 二、主题和样式优化

### 2.1 配色方案

| 元素 | 颜色 |
|------|------|
| 头部背景 | `linear-gradient(135deg, #667eea 0%, #764ba2 50%, #6B73FF 100%)` |
| 头部文字 | `#ffffff` |
| 页面背景 | `#f8fafc` |
| 卡片背景 | `#ffffff` |
| 卡片边框 | `#e2e8f0` |
| 主按钮 | `linear-gradient(90deg, #3b82f6, #2563eb)` |
| 标题文字 | `#1e293b` |
| 正文文字 | `#64748b` |

### 2.2 CSS 优化

**新增样式类：**
- `.header-banner` - 头部横幅
- `.header-main` - 头部主区域（图标+标题）
- `.card-title` - 卡片标题
- `.content-card` - 内容卡片
- `.primary-btn` - 主按钮样式
- `.model-status-card` - 模型状态卡片
- `.tab-nav` - Tab 导航样式
- `.tabitem` - Tab 内容样式

**间距系统：**
- 使用 16px/24px 网格系统
- 统一组件间距
- 优化内边距和外边距

**响应式设计：**
- 移动端适配（@media max-width: 768px）
- 头部在小屏幕上调整布局
- 容器宽度自适应

---

## 三、功能增强

### 3.1 模型管理优化

**默认模型选择：**
- 模型选择器默认选择 "Qwen3-ASR-1.7B"
- 如果该模型不存在，则选择第一个可用模型

**代码位置：** `qwen_asr/cli/webui/components.py::create_model_selector()`

```python
# 默认选择 Qwen3-ASR-1.7B，如果不存在则选择第一个
default_model = "Qwen3-ASR-1.7B"
if default_model not in available_models:
    default_model = available_models[0] if available_models else None
```

### 3.2 启动时自动加载模型

**功能说明：**
- WebUI 启动时自动预加载指定的 ASR 模型
- 避免首次识别时的等待时间
- 控制台显示加载进度

**代码位置：** `qwen_asr/cli/webui/app.py::create_app()`

```python
# 预加载模型
if preload_model:
    print(f"🚀 正在预加载模型: {asr_checkpoint}")
    model_manager.get_model()
    print(f"✅ 模型加载完成")
```

### 3.3 模型加载状态显示

**功能说明：**
- 实时显示模型是否已加载
- 状态图标：✅ 已加载 / ⏳ 未加载
- 显示当前模型名称
- 提供刷新状态按钮

**代码位置：** `qwen_asr/cli/webui/components.py::_get_model_status_html()`

**状态判断：**
```python
is_loaded = model_manager.is_loaded()
if is_loaded:
    status_icon = "✅"
    status_text = "已加载"
    status_color = "#22c55e"
else:
    status_icon = "⏳"
    status_text = "未加载（将在首次识别时加载）"
    status_color = "#f59e0b"
```

---

## 四、Bug 修复

### 4.1 vLLM 路径问题修复

**问题描述：**
```
ERROR: Repo id must be in the form 'repo_name' or 'namespace/repo_name':
'./models/Qwen3-ASR-1.7B'. Use `repo_type` argument if needed.
```

**原因分析：**
- vLLM 后端将相对路径当作 HuggingFace repo id
- 需要将相对路径转换为绝对路径

**解决方案：**

1. **启动时路径转换**（`app.py::launch_app()`）：
```python
# 将相对路径转换为绝对路径（vLLM 需要绝对路径）
asr_checkpoint = args.asr_checkpoint
if asr_checkpoint and not asr_checkpoint.startswith("/") and os.path.exists(asr_checkpoint):
    asr_checkpoint = os.path.abspath(asr_checkpoint)
```

2. **模型切换时路径转换**（`components.py::handle_model_switch()`）：
```python
new_model_path = os.path.join(models_dir, selected_model)
# 转换为绝对路径（vLLM 需要绝对路径）
new_model_path = os.path.abspath(new_model_path)
```

### 4.2 离线模式设置

**问题描述：**
- vLLM 启动时尝试从 HuggingFace 获取模型信息
- 导致错误日志和启动延迟

**解决方案：**
设置环境变量强制离线模式（`app.py::launch_app()`）：

```python
# 设置离线模式，避免 vLLM 尝试从 HuggingFace 获取模型信息
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
```

**效果：**
- vLLM 直接从本地路径加载模型
- 不再尝试连接 HuggingFace
- 消除错误日志

---

## 五、技术要点和经验总结

### 5.1 Gradio 6.0+ 主题和 CSS 处理

**关键点：**
- 主题和 CSS 不能在 `gr.Blocks()` 初始化时传递
- 需要存储为属性，在 `launch()` 时使用

```python
# 在 Gradio 6.0+ 中，theme 和 css 需要存储为属性
demo._theme = create_theme()
demo._css = get_custom_css()

# 在 launch() 时传递
if hasattr(demo, '_theme'):
    launch_kwargs['theme'] = demo._theme
if hasattr(demo, '_css'):
    launch_kwargs['css'] = demo._css
```

### 5.2 Gradio 组件渲染控制

**问题：**
- 某些组件需要在特定位置渲染，但创建时在其他地方

**解决方案：**
使用 `render=False` 参数延迟渲染：

```python
# 创建时不渲染
timestamp_json = gr.JSON(label="时间戳数据", render=False)
viz_button = gr.Button("可视化", render=False)

# 在需要的位置渲染
with gr.Accordion("时间戳数据"):
    out_ts.render()
    viz_btn.render()
```

### 5.3 模型管理器懒加载设计

**优点：**
- 启动快速，不阻塞 UI
- 按需加载，节省内存
- 支持模型切换

**实现：**
```python
class ModelManager:
    def get_model(self):
        """按需加载并返回模型"""
        with self._lock:
            if self._model is None:
                self._model = self._load_model()
            return self._model
```

### 5.4 路径处理最佳实践

**原则：**
1. 始终使用绝对路径传递给 vLLM
2. 检查路径是否存在再转换
3. 处理相对路径和绝对路径的兼容性

```python
if path and not path.startswith("/") and os.path.exists(path):
    path = os.path.abspath(path)
```

### 5.5 CSS 设计原则

**卡片式设计：**
- 使用白色背景 + 浅灰边框
- 添加轻微阴影增强层次感
- 统一圆角（8px-12px）

**间距系统：**
- 小间距：8px
- 中间距：16px
- 大间距：24px
- 超大间距：32px

**颜色使用：**
- 主色：蓝色系（#3b82f6）
- 辅助色：紫色系（#764ba2）
- 文字：深灰色（#1e293b）
- 次要文字：中灰色（#64748b）

---

## 六、文件修改清单

### 修改的文件

1. **qwen_asr/cli/webui/components.py**
   - 重构 `create_header()` - 新的头部设计
   - 重构 `build_ui_layout()` - 双 Tab 布局
   - 更新 `create_info_section()` - HTML 格式系统信息
   - 更新 `create_model_selector()` - 默认选择 Qwen3-ASR-1.7B
   - 更新 `create_output_panel()` - 调整输出行数
   - 新增 `_get_model_status_html()` - 模型状态显示
   - 更新 `handle_model_switch()` - 路径转换

2. **qwen_asr/cli/webui/theme.py**
   - 更新 `create_theme()` - 专业蓝色调主题
   - 重写 `get_custom_css()` - 新的卡片式样式
   - 添加 Tab 样式
   - 添加模型状态卡片样式
   - 优化响应式设计

3. **qwen_asr/cli/webui/app.py**
   - 更新 `create_app()` - 添加预加载模型功能
   - 更新 `launch_app()` - 路径转换和离线模式设置

### 未修改的文件

- `qwen_asr/cli/webui/handlers.py` - 事件处理器
- `qwen_asr/cli/webui/utils.py` - 工具函数
- `qwen_asr/cli/webui/model_manager.py` - 模型管理器

---

## 七、后续维护建议

### 7.1 代码维护

1. **保持样式一致性**
   - 新增组件时遵循现有的卡片式设计
   - 使用统一的间距系统（16px/24px）
   - 保持配色方案一致

2. **功能扩展**
   - 新增功能优先考虑放在哪个 Tab
   - 保持主要功能在"语音识别" Tab
   - 管理功能放在"模型管理" Tab

3. **性能优化**
   - 监控模型加载时间
   - 考虑添加加载进度条
   - 优化大批量音频处理

### 7.2 已知限制

1. **模型切换**
   - 切换模型后需要重新识别才会加载新模型
   - 考虑添加"立即加载"按钮

2. **状态刷新**
   - 模型状态需要手动刷新
   - 考虑添加自动刷新机制

3. **错误处理**
   - 模型加载失败时的错误提示可以更友好
   - 考虑添加重试机制

### 7.3 测试建议

**功能测试：**
- [ ] 音频上传和识别
- [ ] 麦克风录音和识别
- [ ] 语言选择功能
- [ ] 时间戳功能（如果启用）
- [ ] 模型切换功能
- [ ] 模型状态刷新

**兼容性测试：**
- [ ] Chrome/Edge 浏览器
- [ ] Firefox 浏览器
- [ ] Safari 浏览器
- [ ] 移动端浏览器

**性能测试：**
- [ ] 启动时间
- [ ] 模型加载时间
- [ ] 识别响应时间
- [ ] 内存占用

---

## 八、版本历史

### v2.0 (2026-01-31)
- ✨ 全新双 Tab 卡片式界面设计
- 🎨 蓝紫色渐变头部，居中显示
- ⚡ 启动时自动预加载模型
- 📊 实时模型加载状态显示
- 🐛 修复 vLLM 路径问题
- 🔧 设置离线模式避免 HuggingFace 检查
- 🎯 模型选择器默认选择 Qwen3-ASR-1.7B

### v1.0 (原始版本)
- 基础 WebUI 功能
- 3列布局设计
- 模型切换功能
- 时间戳可视化

---

## 九、联系方式

**二次开发者：** 科哥
**微信：** 312088415
**公众号：** 科哥玩AI

**承诺：** 永远开源使用，但需保留版权信息。

---

*最后更新：2026-01-31*
