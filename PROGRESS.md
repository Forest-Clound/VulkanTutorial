# Vulkan Tutorial 翻译进度

由 `python -I -X utf8 _tools/vt.py status --write` 生成于 2026-12-06 23:19:08，不要手改；要看最新进度重新运行它即可。

源站点：https://docs.vulkan.org/tutorial/latest/ （Khronos Vulkan® Tutorial，docs.vulkan.org）。
成品：每个页面目录下的 `index.html`，是自带样式的英中对照页；根目录的 `index.html` 是全部页面的总目录。

## 概况

已完成 **436 / 436** 页。

| 分组 | 作者 / 许可证 | 页数 | 已抓取 | 已准备 | 翻译中 | 完成 | 待译字符 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 基础教程（Khronos Vulkan Tutorial） | Alexander Overvoorde / Khronos / CC BY-SA 4.0 | 43 | 43 | 0 | 0 | 43 | 0 |
| 光线追踪课程（Ray Tracing） | Arm Limited / CC BY-SA 4.0 | 8 | 8 | 0 | 0 | 8 | 0 |
| SIGGRAPH 2026 课程（How to write a Vulkan application in 2026） | Arm Limited / CC BY-SA 4.0 | 1 | 1 | 0 | 0 | 1 | 0 |
| 构建简单的引擎（Building a Simple Engine） | Holochip Corporation / Apache-2.0 | 83 | 83 | 0 | 0 | 83 | 0 |
| AI 辅助的 Vulkan 开发（AI-Assisted Vulkan Development） | Holochip Corporation / Apache-2.0 | 33 | 33 | 0 | 0 | 33 | 0 |
| Vulkan 计算进阶（Advanced Vulkan Compute） | Holochip Corporation / Apache-2.0 | 46 | 46 | 0 | 0 | 46 | 0 |
| 同步 2（Synchronization 2） | Holochip Corporation / Apache-2.0 | 36 | 36 | 0 | 0 | 36 | 0 |
| glTF 进阶：高性能角色管线（Advanced glTF: High-Performance Character Pipelines） | Holochip Corporation / Apache-2.0 | 40 | 40 | 0 | 0 | 40 | 0 |
| 机器学习推理（Machine Learning Inference） | Holochip Corporation / Apache-2.0 | 66 | 66 | 0 | 0 | 66 | 0 |
| OpenXR 与 Vulkan 1.3 空间计算（OpenXR and Vulkan 1.3 Spatial Computing） | Holochip Corporation / Apache-2.0 | 80 | 80 | 0 | 0 | 80 | 0 |

## 目录结构

```
translations/vulkan-tutorial/
├── PROGRESS.md          本文件：进度表和续作说明
├── pages.json           页面清单（id、分组、标题、许可证）
├── index.html           总目录：链接到各页译文
├── _shared/             nav.json（站点导航树）、glossary.json（全站术语表）、NOTES.md（译者须知）、
│                       site-nav.css / site-nav.js / site-nav-data.js（全站目录侧边栏的样式、行为、数据）、sections_zh.json（章节的中文名）
├── _tools/              vt.py（本工具）、receiver.py（接收浏览器抓取的页面和图片）、crawl-snippet.md、media-snippet.md、
│                       grep_terms.py（查全站术语表）、show_block.py（看一个块的原文和译文）、
│                       grep_zh.py / count_zh.py / pairs_zh.py（在译文里查某种写法、数多数派、看某个英文词被译成了什么）
├── _media/              页面里的图片（每张一个目录，manifest.json 登记原地址和校验值），不可信数据，只读
├── _attachments/        页面链接的示例代码、着色器源文件等（每个文件一个目录，manifest.json 登记原地址和校验值），不可信数据，只读
├── _raw/<页面id>/       抓取到的原始 HTML，不可信数据，只读
└── <页面id>/           一页的成品：index.html + work/（source.md、meta.json、blocks.txt、zh/ 译文）
```

页面 id 就是站点里的相对路径，例如 `03_Drawing_a_triangle/00_Setup/00_Base_code`。

## 怎么续作

1. **看进度**：`python -I -X utf8 _tools/vt.py status`。
2. **抓取**：docs.vulkan.org 挡命令行下载，只能在应用内浏览器里逐页打开后把正文 POST 给本地接收程序。
   先启动 `_tools/receiver.py`（参数见文件开头），再按 `_tools/crawl-snippet.md` 里的脚本抓；
   要抓的地址由接收程序的 `/next` 接口给出（`vt.py crawl-list`）。
3. **准备**：`python -I -X utf8 _tools/vt.py prepare-all <组名>`，每页做转换、核对、分块、冻结、预检。
   输出里 `verify ok` 表示：生成页面里的原文和抓到的原文逐词一致，代码块的先后、正文的位置和原文一致，
   图片、链接地址、图注一致。出现 `verify DIFF` 或 `precheck FAILED` 的页面用 `vt.py verify <页面id>` 看明细，
   `vt.py rehearse <页面id>` 可以不动页面目录试转换，人工确认后再翻译。
   转换结果变了、而页面已经有译文时：`vt.py prepare <页面id> --remap` 会重新分块，并按原文把旧译文对到新的块号上，
   对不上的块（被拆开或并过的）列出来人工补译：写成 `work/fix.json`（`{"b015": "译文"}`）后 `vt.py fill <页面id> <fix.json>`。
4. **翻译**：按 `_shared/NOTES.md` 的约定，对照 `<页面id>/work/blocks.txt` 把译文写进 `work/zh/*.txt`。
5. **收尾**：`python -I -X utf8 _tools/vt.py finish <页面id>`，通过后写 `work/.done` 和 `work/blocks.done.txt`
   （后者是译文当初对着翻译的分块清单，重映射要用）。状态行里的 `图片 本地 N，外链 M`、`附件 本地 N，外链 M`：外链是还链接原网站的个数。
   页面左侧的全站目录侧边栏是 `finish` 的最后一步加进成品的（`inject_sidenav`）：样式和行为在 `_shared/site-nav.css`、`site-nav.js`，
   数据在 `site-nav-data.js`（`status --write`、`set-titles` 会重新生成），章节的中文名在 `_shared/sections_zh.json`。只改样式或行为不用重建页面。
6. **图片和附件**：成品页面里的图片指向本地文件 `_media/<地址哈希>/<文件名>`，示例代码、着色器源文件的下载链接指向
   `_attachments/<地址哈希>/<文件名>`，`finish` 自动改写，离线打开也有图、也能点开代码。
   `vt.py media-status`、`vt.py attachment-status` 看进度；页面引用了还没取回的文件时，按 `_tools/media-snippet.md` 在应用内浏览器里取回，再 `vt.py refresh`。
   站点正文里没有嵌入的视频，只有 3 个指向 YouTube 的外链，保留为链接。
   原网站上有 11 个示例代码链接本身是坏的（`_attachments/simple_engine/*.cpp` 返回 404），只能保留为原链接。
   收尾时跑一遍 `vt.py check-links`：成品页面里指向本地图片、附件的相对地址应当全部存在。
7. **术语统一**：`vt.py add-terms <json>` 往全站术语表里加词；`vt.py qa-terms` 列出各页译文里和术语表不一致的地方；
   `vt.py set-terms <json>` 改写已有词条的译法（或把太泛的词改成不显示）；`vt.py zh-sub <json>` 对译文做统一替换，
   每条都带上原文正则；同一个英文词在不同课程里译法不同的（downsample：图形“降采样”、机器学习“下采样”）还要列出页面，
   `"no_code": true` 不动代码块；做完一批替换跑 `vt.py qa-dup`（查“X（X）”这种括号内外重复的残留）；
   `vt.py refresh` 把所有已完成页面按当前术语表重建一遍。
8. **更新进度**：`python -I -X utf8 _tools/vt.py status --write`。

`source.md` 冻结后不要再改；确需修改就改完重新 `prepare --force` 并逐块核对译文位置。

## 转换前的预处理

转换调用的是 webpage-translator skill 自带的 `html_to_md.py`，那个脚本没有改动。它的取舍会丢或挪动这个站点上的内容，
所以 `vt.py` 先对抓到的 HTML 的副本做预处理（见 `vt.py` 里的 `Sanitizer`、`fix_math`、`fix_lists`、`fix_dl`、`fix_source_md`）：

1. 代码里的注释会被当成站点杂物删掉（class 名里的 comment 命中了它的过滤正则）：改个 class 名。
2. 提示块（Note、Warning…）的排版表会被当成真表格：拆掉，只留正文。
3. id 或 class 里带 navigation、share、menu、hidden 的标题会被误删：先做上标记保住它。
4. 代码块旁的语言标签和复制按钮：删掉，生成页面自带代码栏。
5. 列表项里的代码块、表格会被挪到整个列表后面，顺序还是乱的：按原文顺序拆开列表，编号用 `start` 续上。
6. 定义列表的 dd 里的段落、列表会被并成一行：把 dd 换成它里面的各个块。
7. article 里没有 h1 的页面会被安上浏览器标签页的标题（“Untitled :: Vulkan Documentation Project”）：用站点导航里的名字补一个。
8. 上游有个外链写成了 `#https://…`：去掉多出来的 `#`。
9. 正文里的字面方括号、落单的星号会让 skill 的 `build.py` 报 stray Markdown marker：转换之后加上反斜杠转义（`\[`、`\]`、`\*`），译文里照抄。
10. MathJax 渲染的公式（`<svg role="img">`，机器学习等课程里 29 个页面共 259 个）会被整个丢掉：换成写成行内代码的占位符 `⟦LaTeX 源码⟧`，
    译者照抄；`build.py` 的 build、check 照常对着占位符文本，之后 `vt.py` 把它换回公式图形（`fix_math`、`restore_math`）。
    独占一行的公式是只含占位符的块，`finish` 自动照抄到 `work/zh/00_formula.txt`，不用手翻；核对项里多了一条“公式个数与源码一致”。

`build.py check` 还会在整页 HTML 里找 `{{` 当作残留的模板占位符，代码里的 C++ 聚合初始化也会命中；
`vt.py finish` 只在页面里的 `{{` 全都位于代码块里时把这一条当作误报放行，其余问题照常算失败。

## 逐页状态

### 基础教程（Khronos Vulkan Tutorial）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `00_Introduction` | Khronos Vulkan® Tutorial | Khronos Vulkan® 教程 | 72 |  |
| 完成 | `01_Overview` | Overview | 概述 | 66 | 16638 |
| 完成 | `02_Build_and_development_environment` | Build and Development Environment | 构建与开发环境 | 193 | 22771 |
| 完成 | `03_Drawing_a_triangle/00_Setup/00_Base_code` | Base code | 基础代码 | 61 | 10130 |
| 完成 | `03_Drawing_a_triangle/00_Setup/01_Instance` | Instance | 实例 | 41 | 5731 |
| 完成 | `03_Drawing_a_triangle/00_Setup/02_Validation_layers` | Validation layers | 验证层 | 78 | 11866 |
| 完成 | `03_Drawing_a_triangle/00_Setup/03_Physical_devices_and_queue_families` | Physical devices and queue families | 物理设备与队列族 | 43 | 4583 |
| 完成 | `03_Drawing_a_triangle/00_Setup/04_Logical_device_and_queues` | Logical device and queues | 逻辑设备与队列 | 55 | 7372 |
| 完成 | `03_Drawing_a_triangle/01_Presentation/00_Window_surface` | Window surface | 窗口表面 | 34 | 6667 |
| 完成 | `03_Drawing_a_triangle/01_Presentation/01_Swap_chain` | Swap chain | 交换链 | 95 | 16115 |
| 完成 | `03_Drawing_a_triangle/01_Presentation/02_Image_views` | Image views | 图像视图 | 25 | 3811 |
| 完成 | `03_Drawing_a_triangle/02_Graphics_pipeline_basics/00_Introduction` | Introduction | 简介 | 19 | 5118 |
| 完成 | `03_Drawing_a_triangle/02_Graphics_pipeline_basics/01_Shader_modules` | Shader modules | 着色器模块 | 93 | 16527 |
| 完成 | `03_Drawing_a_triangle/02_Graphics_pipeline_basics/02_Fixed_functions` | Fixed functions | 固定功能 | 89 | 15035 |
| 完成 | `03_Drawing_a_triangle/02_Graphics_pipeline_basics/03_Dynamic_rendering` | Dynamic Rendering | 动态渲染 | 15 | 2428 |
| 完成 | `03_Drawing_a_triangle/02_Graphics_pipeline_basics/04_Conclusion` | Conclusion | 总结 | 24 | 3820 |
| 完成 | `03_Drawing_a_triangle/03_Drawing/00_Dynamic_rendering` | Dynamic Rendering | 动态渲染 | 13 | 2199 |
| 完成 | `03_Drawing_a_triangle/03_Drawing/01_Command_buffers` | Command Buffers | 命令缓冲区 | 82 | 9417 |
| 完成 | `03_Drawing_a_triangle/03_Drawing/02_Rendering_and_presentation` | Rendering and presentation | 渲染与呈现 | 95 | 16064 |
| 完成 | `03_Drawing_a_triangle/03_Drawing/03_Frames_in_flight` | Frames in flight | 在途帧 | 29 | 6232 |
| 完成 | `03_Drawing_a_triangle/04_Swap_chain_recreation` | Swap chain recreation | 交换链重建 | 49 | 8271 |
| 完成 | `04_Vertex_buffers/00_Vertex_input_description` | Vertex input description | 顶点输入描述 | 45 | 6648 |
| 完成 | `04_Vertex_buffers/01_Vertex_buffer_creation` | Vertex buffer creation | 创建顶点缓冲区 | 64 | 9043 |
| 完成 | `04_Vertex_buffers/02_Staging_buffer` | Staging buffer | 暂存缓冲区 | 47 | 8041 |
| 完成 | `04_Vertex_buffers/03_Index_buffer` | Index buffer | 索引缓冲区 | 30 | 5894 |
| 完成 | `05_Uniform_buffers/00_Descriptor_set_layout_and_buffer` | Descriptor layout and buffer | 描述符布局与缓冲区 | 69 | 11330 |
| 完成 | `05_Uniform_buffers/01_Descriptor_pool_and_sets` | Descriptor pool and sets | 描述符池与描述符集 | 77 | 9870 |
| 完成 | `06_Texture_mapping/00_Images` | Images | 图像 | 118 | 21366 |
| 完成 | `06_Texture_mapping/01_Image_view_and_sampler` | Image view and sampler | 图像视图与采样器 | 67 | 8903 |
| 完成 | `06_Texture_mapping/02_Combined_image_sampler` | Combined image sampler | 组合图像采样器 | 46 | 7921 |
| 完成 | `07_Depth_buffering` | Depth Buffering | 深度缓冲 | 95 | 11099 |
| 完成 | `08_Loading_models` | Loading Models | 加载模型 | 65 | 10389 |
| 完成 | `09_Generating_Mipmaps` | Generating Mipmaps | 生成 Mipmap | 84 | 12543 |
| 完成 | `10_Multisampling` | Multisampling | 多重采样 | 59 | 8456 |
| 完成 | `11_Compute_Shader` | Compute Shader | 计算着色器 | 171 | 27154 |
| 完成 | `12_Ecosystem_Utilities_and_Compatibility` | Ecosystem Utilities and GPU Compatibility | 生态工具与 GPU 兼容性 | 128 | 9371 |
| 完成 | `13_Vulkan_Profiles` | Vulkan Profiles: Simplifying Feature Detection | Vulkan Profiles：简化特性检测 | 99 | 7235 |
| 完成 | `14_Android` | Android: Taking Your Vulkan App Mobile | Android：让 Vulkan 应用走向移动端 | 158 | 15797 |
| 完成 | `15_GLTF_KTX2_Migration` | Migrating to Modern Asset Formats: glTF and KTX2 | 迁移到现代资产格式：glTF 与 KTX2 | 181 | 10890 |
| 完成 | `16_Multiple_Objects` | Rendering Multiple Objects | 渲染多个物体 | 75 | 4606 |
| 完成 | `17_Multithreading` | Multithreading with Vulkan | Vulkan 多线程编程 | 65 | 5166 |
| 完成 | `conclusion` | Conclusion | 总结 | 38 | 7401 |
| 完成 | `90_FAQ` | Frequently Asked Questions | 常见问题（FAQ） | 18 | 2193 |

### 光线追踪课程（Ray Tracing）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `courses/18_Ray_tracing/00_Overview` | SIGGRAPH 2025: Hands-on Vulkan Ray Tracing with Dynamic Rendering | SIGGRAPH 2025：动手实践——基于动态渲染的 Vulkan 光线追踪 | 42 | 5474 |
| 完成 | `courses/18_Ray_tracing/01_Dynamic_rendering` | Dynamic Rendering | 动态渲染 | 27 | 2385 |
| 完成 | `courses/18_Ray_tracing/02_Acceleration_structures` | Acceleration Structures (BLAS/TLAS) | 加速结构（BLAS/TLAS） | 63 | 8483 |
| 完成 | `courses/18_Ray_tracing/03_Ray_query_shadows` | Ray Query Shadows (Opaque Geometry) | 光线查询阴影（不透明几何体） | 27 | 3013 |
| 完成 | `courses/18_Ray_tracing/04_TLAS_animation` | TLAS Animation | TLAS 动画 | 30 | 3539 |
| 完成 | `courses/18_Ray_tracing/05_Shadow_transparency` | Implementing Transparency in Shadows | 在阴影中实现透明 | 83 | 8514 |
| 完成 | `courses/18_Ray_tracing/06_Reflections` | Ray Query Reflections | 光线查询反射 | 36 | 2769 |
| 完成 | `courses/18_Ray_tracing/07_Conclusion` | Conclusion | 总结 | 20 | 2558 |

### SIGGRAPH 2026 课程（How to write a Vulkan application in 2026）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `courses/siggraph2026_vk_tutorial/00_Overview` | SIGGRAPH 2026: How to write a Vulkan application in 2026 | SIGGRAPH 2026：2026 年如何编写 Vulkan 应用程序 | 23 | 2287 |

### 构建简单的引擎（Building a Simple Engine）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `Building_a_Simple_Engine/introduction` | Building a Simple Engine: Introduction | 构建简单的引擎：简介 | 38 | 6033 |
| 完成 | `Building_a_Simple_Engine/Engine_Architecture/01_introduction` | Engine Architecture: Introduction | 引擎架构：简介 | 29 | 5950 |
| 完成 | `Building_a_Simple_Engine/Engine_Architecture/02_architectural_patterns` | Engine Architecture: Architectural Patterns | 引擎架构：架构模式 | 63 | 6446 |
| 完成 | `Building_a_Simple_Engine/Engine_Architecture/03_component_systems` | Engine Architecture: Component Systems | 引擎架构：组件系统 | 47 | 3459 |
| 完成 | `Building_a_Simple_Engine/Engine_Architecture/04_resource_management` | Engine Architecture: Resource Management | 引擎架构：资源管理 | 128 | 22268 |
| 完成 | `Building_a_Simple_Engine/Engine_Architecture/05_rendering_pipeline` | Engine Architecture: Rendering Pipeline | 引擎架构：渲染管线 | 181 | 24961 |
| 完成 | `Building_a_Simple_Engine/Engine_Architecture/06_event_systems` | Engine Architecture: Event Systems | 引擎架构：事件系统 | 65 | 4489 |
| 完成 | `Building_a_Simple_Engine/Engine_Architecture/conclusion` | Engine Architecture: Conclusion | 引擎架构：总结 | 26 | 7265 |
| 完成 | `Building_a_Simple_Engine/Camera_Transformations/01_introduction` | Camera & Transformations: Introduction | 相机与变换：简介 | 19 | 2102 |
| 完成 | `Building_a_Simple_Engine/Camera_Transformations/02_math_foundations` | Camera & Transformations: Mathematical Foundations | 相机与变换：数学基础 | 349 | 24883 |
| 完成 | `Building_a_Simple_Engine/Camera_Transformations/03_transformation_matrices` | Camera & Transformations: Transformation Matrices | 相机与变换：变换矩阵 | 38 | 2406 |
| 完成 | `Building_a_Simple_Engine/Camera_Transformations/04_camera_implementation` | Camera & Transformations: Camera Implementation | 相机与变换：相机实现 | 166 | 22172 |
| 完成 | `Building_a_Simple_Engine/Camera_Transformations/05_vulkan_integration` | Camera & Transformations: Vulkan Integration | 相机与变换：Vulkan 集成 | 44 | 3298 |
| 完成 | `Building_a_Simple_Engine/Camera_Transformations/06_conclusion` | Camera & Transformations: Conclusion | 相机与变换：总结 | 27 | 3114 |
| 完成 | `Building_a_Simple_Engine/Lighting_Materials/01_introduction` | Introduction to Lighting & Materials | 光照与材质简介 | 110 | 9039 |
| 完成 | `Building_a_Simple_Engine/Lighting_Materials/02_lighting_models` | Lighting Models | 光照模型 | 115 | 11100 |
| 完成 | `Building_a_Simple_Engine/Lighting_Materials/03_push_constants` | Push Constants | 推送常量 | 33 | 2801 |
| 完成 | `Building_a_Simple_Engine/Lighting_Materials/04_lighting_implementation` | PBR Lighting Implementation | PBR 光照实现 | 134 | 29481 |
| 完成 | `Building_a_Simple_Engine/Lighting_Materials/05_vulkan_integration` | Vulkan Integration | Vulkan 集成 | 34 | 4059 |
| 完成 | `Building_a_Simple_Engine/Lighting_Materials/07_shadows` | Shadows: Ray Query Integration | 阴影：光线查询集成 | 64 | 7221 |
| 完成 | `Building_a_Simple_Engine/Lighting_Materials/06_conclusion` | Conclusion | 总结 | 28 | 4706 |
| 完成 | `Building_a_Simple_Engine/GUI/01_introduction` | Introduction | 简介 | 26 | 5001 |
| 完成 | `Building_a_Simple_Engine/GUI/02_imgui_setup` | ImGui setup | ImGui 的设置 | 90 | 9363 |
| 完成 | `Building_a_Simple_Engine/GUI/03_input_handling` | Input handling | 输入处理 | 41 | 3450 |
| 完成 | `Building_a_Simple_Engine/GUI/04_ui_elements` | UI elements | 界面元素 | 117 | 7643 |
| 完成 | `Building_a_Simple_Engine/GUI/05_vulkan_integration` | Vulkan integration | Vulkan 集成 | 115 | 12304 |
| 完成 | `Building_a_Simple_Engine/GUI/06_conclusion` | Conclusion | 总结 | 60 | 7896 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/01_introduction` | Loading Models: Introduction | 加载模型：简介 | 16 | 4908 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/02_project_setup` | Loading Models: Asset Pipeline Concepts | 加载模型：资产管线概念 | 233 | 13280 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/03_model_system` | Loading Models: Implementing the Model Loading System | 加载模型：实现模型加载系统 | 80 | 8965 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/04_loading_gltf` | Loading Models: Understanding glTF | 加载模型：理解 glTF | 282 | 24364 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/05_pbr_rendering` | Loading Models: Implementing PBR for glTF Models | 加载模型：为 glTF 模型实现基于物理的渲染（PBR） | 84 | 6647 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/06_multiple_objects` | Loading Models: Managing Multiple Objects | 加载模型：管理多个对象 | 92 | 7275 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/07_scene_rendering` | Loading Models: Rendering the Scene | 加载模型：渲染场景 | 119 | 11511 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/08_animations` | Loading Models: Updating Animations | 加载模型：更新动画 | 168 | 15795 |
| 完成 | `Building_a_Simple_Engine/Loading_Models/09_conclusion` | Loading Models: Conclusion | 加载模型：总结 | 17 | 1656 |
| 完成 | `Building_a_Simple_Engine/Subsystems/01_introduction` | Subsystems: Introduction | 子系统：简介 | 41 | 8306 |
| 完成 | `Building_a_Simple_Engine/Subsystems/02_audio_basics` | Subsystems: Audio Basics | 子系统：音频基础 | 30 | 2600 |
| 完成 | `Building_a_Simple_Engine/Subsystems/03_vulkan_audio` | Subsystems: Vulkan for Audio Processing | 子系统：用 Vulkan 做音频处理 | 54 | 5105 |
| 完成 | `Building_a_Simple_Engine/Subsystems/04_physics_basics` | Subsystems: Physics Basics | 子系统：物理基础 | 39 | 3385 |
| 完成 | `Building_a_Simple_Engine/Subsystems/05_vulkan_physics` | Subsystems: Vulkan for Physics Simulation | 子系统：用 Vulkan 做物理仿真 | 67 | 6865 |
| 完成 | `Building_a_Simple_Engine/Subsystems/06_conclusion` | Subsystems: Conclusion | 子系统：总结 | 69 | 6839 |
| 完成 | `Building_a_Simple_Engine/Tooling/01_introduction` | Tooling: Introduction | 工具链：简介 | 21 | 4358 |
| 完成 | `Building_a_Simple_Engine/Tooling/02_cicd` | Tooling: CI/CD for Vulkan Projects | 工具链：Vulkan 项目的 CI/CD | 62 | 4145 |
| 完成 | `Building_a_Simple_Engine/Tooling/03_debugging_and_renderdoc` | Tooling: Debugging with VK_KHR_debug_utils and RenderDoc | 工具链：使用 VK_KHR_debug_utils 和 RenderDoc 调试 | 52 | 4203 |
| 完成 | `Building_a_Simple_Engine/Tooling/04_crash_minidump` | Tooling: Crash Handling and GPU Crash Dumps | 工具链：崩溃处理与 GPU 崩溃转储 | 87 | 8025 |
| 完成 | `Building_a_Simple_Engine/Tooling/05_extensions` | Tooling: Vulkan Extensions for Robustness | 工具链：提升鲁棒性的 Vulkan 扩展 | 63 | 5713 |
| 完成 | `Building_a_Simple_Engine/Tooling/06_packaging_and_distribution` | Tooling: Packaging and Distribution | 工具链：打包与分发 | 65 | 5278 |
| 完成 | `Building_a_Simple_Engine/Tooling/07_conclusion` | Tooling: Conclusion | 工具链：总结 | 66 | 6401 |
| 完成 | `Building_a_Simple_Engine/Mobile_Development/01_introduction` | Mobile Development: Introduction | 移动开发：简介 | 22 | 4692 |
| 完成 | `Building_a_Simple_Engine/Mobile_Development/02_platform_considerations` | Mobile Development: Platform Considerations | 移动开发：平台考量 | 57 | 5226 |
| 完成 | `Building_a_Simple_Engine/Mobile_Development/03_performance_optimizations` | Mobile Development: Performance Optimizations | 移动开发：性能优化 | 56 | 6760 |
| 完成 | `Building_a_Simple_Engine/Mobile_Development/04_rendering_approaches` | Mobile Development: Rendering Approaches | 移动开发：渲染方式 | 105 | 9779 |
| 完成 | `Building_a_Simple_Engine/Mobile_Development/05_vulkan_extensions` | Mobile Development: Vulkan Extensions | 移动开发：Vulkan 扩展 | 89 | 9344 |
| 完成 | `Building_a_Simple_Engine/Mobile_Development/06_conclusion` | Mobile Development: Conclusion | 移动开发：总结 | 36 | 3654 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/00_introduction` | Opacity Micromaps: Smarter Shadows for the Real World | 不透明度微图（Opacity Micromaps）：面向真实世界的更聪明的阴影 | 13 | 5210 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/01_the_shadow_problem` | Shadows, Light, and the Trouble with Leaves | 阴影、光与树叶带来的麻烦 | 29 | 7973 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/02_why_alpha_testing_is_expensive` | What Your GPU Is Actually Doing | 你的 GPU 究竟在做什么 | 27 | 8140 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/03_what_are_micromaps` | Micromaps: Teaching the Hardware What It Already Should Know | 微图：教会硬件它本来就该知道的事 | 43 | 14927 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/04_hardware_traversal_with_omm` | Inside the Traversal: How the GPU Uses Your Micromap | 深入遍历：GPU 如何使用你的微图 | 41 | 10929 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/05_implementation_overview` | Building Opacity Micromaps in the Simple Engine | 在简单引擎中构建不透明度微图 | 36 | 13770 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/06_results_guidance_and_tradeoffs` | Seeing the Difference and Knowing When to Use It | 看出差别，并知道何时使用 | 28 | 8647 |
| 完成 | `Building_a_Simple_Engine/Courses/Opacity_Micromaps/07_conclusion` | Conclusion: Bridging Art and Hardware | 总结：连接艺术与硬件 | 20 | 5698 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/01_introduction` | Advanced Topics (Simple Engine) | 进阶主题（简单引擎） | 22 | 2895 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Rendering_Pipeline_Overview` | Rendering Pipeline Overview (this sample) | 渲染管线概述（本示例） | 42 | 2477 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Forward_ForwardPlus_Deferred` | Forward, Forward+, and Deferred — choosing the right path | 前向、Forward+ 与延迟——选择合适的路径 | 61 | 4467 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/ForwardPlus_Rendering` | Forward+ Rendering in this Sample | 本示例中的 Forward+ 渲染 | 25 | 1892 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Culling` | Frustum Culling and Distance‑based LOD | 视锥剔除与基于距离的细节层次（LOD） | 31 | 2263 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Mipmaps_and_LOD` | Mipmaps and Level of Detail (LOD) | Mipmap 与细节层次（LOD） | 26 | 1830 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Push_Constants_Per_Object` | Push Constants — per‑object material properties | 推送常量——逐物体的材质属性 | 26 | 2016 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Synchronization_and_Streaming` | Synchronization and Streaming | 同步与流送 | 63 | 4225 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Synchronization_2_Frame_Pacing` | Synchronization 2 and frame pacing in this engine | 本引擎中的 同步 2（Synchronization 2） 与帧节奏 | 44 | 2991 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Descriptor_Indexing_UpdateAfterBind` | Descriptor Indexing and Stable Descriptor Updates | 描述符索引与稳定的描述符更新 | 46 | 3965 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Separate_Image_Sampler_Descriptors` | Separate Image and Sampler Descriptors — when and why | 分离的图像与采样器描述符——何时用、为什么 | 27 | 2115 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Shader_Tile_Image` | VK_EXT_shader_tile_image — fast access to tile data | VK_EXT_shader_tile_image——快速访问瓦片数据 | 25 | 2053 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/GLTF_Animation` | glTF Animation and Transform Composition | glTF 动画与变换组合 | 113 | 8112 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Planar_Reflections` | Planar Reflections in Our Engine | 我们引擎中的平面反射 | 107 | 8301 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Ray_Query_Rendering` | Ray query rendering | 光线查询渲染 | 63 | 3902 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Ray_Query_Reflections_and_Transparency` | Ray query: reflections & transparency | 光线查询：反射与透明 | 53 | 3337 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Dynamic_Rendering_Local_Read` | VK_KHR_dynamic_rendering_local_read — keeping color data in tile memory | VK_KHR_dynamic_rendering_local_read——把颜色数据留在瓦片内存里 | 25 | 1986 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Robustness2` | VK_EXT_robustness2 — safer defaults for real‑world engines | VK_EXT_robustness2——为真实世界的引擎提供更安全的默认值 | 34 | 2815 |
| 完成 | `Building_a_Simple_Engine/Advanced_Topics/Direct_To_Display` | Direct-to-Display Rendering with VK_KHR_display | 使用 VK_KHR_display 直接渲染到显示器 | 26 | 15066 |
| 完成 | `Building_a_Simple_Engine/Appendix/appendix` | Appendix: | 附录： | 87 | 7216 |

### AI 辅助的 Vulkan 开发（AI-Assisted Vulkan Development）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `AI_Assisted_Vulkan/introduction` | AI-Assisted Vulkan Development | AI 辅助的 Vulkan 开发 | 27 | 5317 |
| 完成 | `AI_Assisted_Vulkan/02_environment_setup/01_introduction` | Environment Setup | 环境搭建 | 28 | 5422 |
| 完成 | `AI_Assisted_Vulkan/02_environment_setup/02_jetbrains_clion_android_studio` | JetBrains CLion & Android Studio | JetBrains CLion 与 Android Studio | 43 | 8373 |
| 完成 | `AI_Assisted_Vulkan/02_environment_setup/03_visual_studio` | Visual Studio: Windows-Native Development | Visual Studio：Windows 原生开发 | 26 | 4240 |
| 完成 | `AI_Assisted_Vulkan/02_environment_setup/04_xcode_apple` | Xcode & Apple Silicon | Xcode 与 Apple Silicon | 29 | 5218 |
| 完成 | `AI_Assisted_Vulkan/02_environment_setup/05_goose_native_agent` | Goose: Autonomous Agent & Local Intelligence | Goose：自主智能体与本地智能 | 63 | 7221 |
| 完成 | `AI_Assisted_Vulkan/02_environment_setup/06_mcp_context_bridge` | The Context Bridge: Model Context Protocol (MCP) | 上下文桥（Context Bridge）：模型上下文协议（MCP） | 24 | 4617 |
| 完成 | `AI_Assisted_Vulkan/03_model_selection_specialization/01_introduction` | Model Selection & Specialization: Introduction | 模型选择与专门化：简介 | 23 | 3489 |
| 完成 | `AI_Assisted_Vulkan/03_model_selection_specialization/02_base_models` | Selecting the Base Model | 选择基础模型 | 51 | 8850 |
| 完成 | `AI_Assisted_Vulkan/03_model_selection_specialization/03_hardware_vram` | Hardware & VRAM Budgeting | 硬件与显存预算 | 37 | 4113 |
| 完成 | `AI_Assisted_Vulkan/03_model_selection_specialization/04_rag_mcp_specialization` | MCP & RAG Specialization | MCP 与 RAG 专门化 | 58 | 6474 |
| 完成 | `AI_Assisted_Vulkan/03_model_selection_specialization/05_fine_tuning_lora` | Fine-Tuning for Your Engine (LoRA) | 为你的引擎做微调（LoRA） | 52 | 6586 |
| 完成 | `AI_Assisted_Vulkan/04_multimodal_ai/01_introduction` | Multimodal AI: Visual Reasoning Capabilities | 多模态 AI：视觉推理能力 | 15 | 3105 |
| 完成 | `AI_Assisted_Vulkan/04_multimodal_ai/02_multimodal_models` | Understanding Multimodal Models: Vision for Graphics | 了解多模态模型：面向图形的视觉 | 24 | 3260 |
| 完成 | `AI_Assisted_Vulkan/04_multimodal_ai/03_visual_bug_diagnosis` | Visual Bug Diagnosis: Identifying Graphics Artifacts | 视觉类 bug 诊断：识别图形伪影 | 33 | 3573 |
| 完成 | `AI_Assisted_Vulkan/04_multimodal_ai/04_expectations_limits` | Setting Realistic Expectations: The Limits of Vision | 设定合理的期望：视觉的局限 | 14 | 2443 |
| 完成 | `AI_Assisted_Vulkan/05_workflow/01_introduction` | Workflow: System Design to Implementation | 工作流：从系统设计到实现 | 19 | 3455 |
| 完成 | `AI_Assisted_Vulkan/05_workflow/02_phase_1_planning` | Phase 1: System Design | 阶段 1：系统设计 | 31 | 4738 |
| 完成 | `AI_Assisted_Vulkan/05_workflow/03_phase_2_implementation` | Phase 2: Implementation | 阶段 2：实现 | 25 | 4066 |
| 完成 | `AI_Assisted_Vulkan/05_workflow/04_phase_3_refactoring` | Phase 3: Refactoring | 阶段 3：重构 | 32 | 3899 |
| 完成 | `AI_Assisted_Vulkan/06_debugging/01_introduction` | Pro-Level Debugging with AI & RenderDoc | 用 AI 和 RenderDoc 做专业级调试 | 22 | 3242 |
| 完成 | `AI_Assisted_Vulkan/06_debugging/02_vuid_autofix` | VUID Auto-Fix: Working Through Validation Layers | VUID 自动修复：逐一解决验证层报错 | 35 | 4160 |
| 完成 | `AI_Assisted_Vulkan/06_debugging/03_renderdoc_ai_integration` | AI + RenderDoc Integration: Automated GPU Analysis | AI + RenderDoc 集成：自动化的 GPU 分析 | 34 | 4140 |
| 完成 | `AI_Assisted_Vulkan/06_debugging/04_shader_debugging_logs` | Shader Debugging & Log Parsing | 着色器调试与日志解析 | 26 | 2685 |
| 完成 | `AI_Assisted_Vulkan/06_debugging/05_gfxreconstruct_ai` | AI-Assisted Trace Analysis: GFXReconstruct | AI 辅助的跟踪分析：GFXReconstruct | 34 | 3915 |
| 完成 | `AI_Assisted_Vulkan/07_advanced_mcp/01_introduction` | Advanced MCP Tooling & Automation | MCP 进阶工具与自动化 | 18 | 2837 |
| 完成 | `AI_Assisted_Vulkan/07_advanced_mcp/02_vulkan_registry_mcp` | The Vulkan Registry & GPUInfo MCP | Vulkan Registry 与 GPUInfo MCP | 24 | 3423 |
| 完成 | `AI_Assisted_Vulkan/07_advanced_mcp/03_agentic_automation_qa` | Agentic Automation & Performance Audits | 智能体自动化与性能审计 | 48 | 6945 |
| 完成 | `AI_Assisted_Vulkan/08_deployment/01_introduction` | Desktop, Mobile, and Embedded Deployment | 桌面、移动与嵌入式部署 | 16 | 2747 |
| 完成 | `AI_Assisted_Vulkan/08_deployment/02_android_ios_mobile` | Android & iOS Deployment | Android 与 iOS 部署 | 26 | 2909 |
| 完成 | `AI_Assisted_Vulkan/08_deployment/03_embedded_safety_critical` | Embedded & Safety Critical Systems | 嵌入式与安全关键系统 | 31 | 3278 |
| 完成 | `AI_Assisted_Vulkan/09_faq` | Common Questions & Troubleshooting (FAQ) | 常见问题与故障排查（FAQ） | 24 | 5227 |
| 完成 | `AI_Assisted_Vulkan/10_final_project` | Final Project: AI-Assisted Graphics Lab | 结业项目：AI 辅助图形实验室 | 39 | 4993 |

### Vulkan 计算进阶（Advanced Vulkan Compute）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `Advanced_Vulkan_Compute/introduction` | Advanced Vulkan Compute: The Power of Parallelism | Vulkan 计算进阶：并行的力量 | 44 | 5382 |
| 完成 | `Advanced_Vulkan_Compute/02_Compute_Architecture/01_introduction` | The Compute Architecture and Execution Model: Introduction | 计算架构与执行模型：简介 | 24 | 4503 |
| 完成 | `Advanced_Vulkan_Compute/02_Compute_Architecture/02_workgroups_and_invocations` | Workgroups and Invocations: The 3D Lattice | 工作组与调用：3D 点阵 | 34 | 4844 |
| 完成 | `Advanced_Vulkan_Compute/02_Compute_Architecture/03_occupancy_and_latency_hiding` | Occupancy and Latency Hiding: Keeping the GPU Busy | 占用率与延迟隐藏：让 GPU 忙起来 | 32 | 4503 |
| 完成 | `Advanced_Vulkan_Compute/02_Compute_Architecture/04_vulkan_1_4_scalar_layouts` | Vulkan 1.4 Scalar Layouts: Tight Packing | Vulkan 1.4 标量布局：紧密排布 | 39 | 6486 |
| 完成 | `Advanced_Vulkan_Compute/03_Memory_Models/01_introduction` | Memory Models and Consistency: Introduction | 内存模型与一致性：简介 | 18 | 3056 |
| 完成 | `Advanced_Vulkan_Compute/03_Memory_Models/02_vulkan_memory_model` | The Vulkan Memory Model: Availability, Visibility, and Domain Operations | Vulkan 内存模型：可用性、可见性与域操作 | 24 | 3833 |
| 完成 | `Advanced_Vulkan_Compute/03_Memory_Models/03_shared_memory_lds` | Shared Memory (LDS): High-Speed Data Exchange | 共享内存（LDS）：高速数据交换 | 30 | 4214 |
| 完成 | `Advanced_Vulkan_Compute/03_Memory_Models/04_memory_consistency` | Memory Consistency: Slang Barriers and Pipeline Stalls | 内存一致性：Slang 屏障与管线停顿 | 31 | 4751 |
| 完成 | `Advanced_Vulkan_Compute/04_Subgroup_Operations/01_introduction` | Subgroup Operations: The Hidden Power | 子组操作：隐藏的力量 | 19 | 3046 |
| 完成 | `Advanced_Vulkan_Compute/04_Subgroup_Operations/02_cross_invocation_communication` | Subgroup Shuffles, Broadcasts, and Arithmetic | 子组 shuffle、广播与算术运算 | 26 | 3488 |
| 完成 | `Advanced_Vulkan_Compute/04_Subgroup_Operations/03_subgroup_partitioning` | Subgroup Partitioning: Ballot and Match | 子组分区：ballot 与 match | 27 | 3717 |
| 完成 | `Advanced_Vulkan_Compute/04_Subgroup_Operations/04_non_uniform_indexing` | Non-Uniform Indexing: Resource Arrays in Subgroups | 非均匀索引：子组中的资源数组 | 28 | 3435 |
| 完成 | `Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/01_introduction` | Heterogeneous Ecosystem: OpenCL on Vulkan | 异构生态：Vulkan 上的 OpenCL | 63 | 10246 |
| 完成 | `Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/02_setup_and_installation` | Setup and Installation: Preparing Your Environment | 环境搭建与安装：准备你的环境 | 33 | 3319 |
| 完成 | `Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/03_clspv_pipeline` | The clspv Pipeline: OpenCL C to SPIR-V | clspv 流水线：从 OpenCL C 到 SPIR-V | 27 | 3135 |
| 完成 | `Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/04_kernel_portability` | Kernel Portability: OpenCL C for Vulkan | 内核可移植性：面向 Vulkan 的 OpenCL C | 25 | 2943 |
| 完成 | `Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/05_clvk_and_layering` | clvk and Layering: OpenCL 3.0 on Vulkan | clvk 与分层：Vulkan 上的 OpenCL 3.0 | 22 | 3154 |
| 完成 | `Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/06_a_practical_sample` | A Practical Sample: Vulkan Rendering Powered by OpenCL | 一个实用的示例：由 OpenCL 驱动的 Vulkan 渲染 | 31 | 5217 |
| 完成 | `Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/07_clspv_for_production` | clspv for Production: OpenCL C as Vulkan SPIR-V | 生产环境中的 clspv：作为 Vulkan SPIR-V 的 OpenCL C | 63 | 8684 |
| 完成 | `Advanced_Vulkan_Compute/06_Advanced_Data_Structures/01_introduction` | Advanced Data Structures on the GPU | GPU 上的高级数据结构 | 18 | 2813 |
| 完成 | `Advanced_Vulkan_Compute/06_Advanced_Data_Structures/02_gpu_resident_trees` | GPU-Resident Trees: BVH and Octrees | 驻留 GPU 的树：包围体层次结构（BVH）与八叉树 | 40 | 6546 |
| 完成 | `Advanced_Vulkan_Compute/06_Advanced_Data_Structures/03_global_atomic_management` | Global Atomic Management: Lock-Free Lists and Queues | 全局原子管理：无锁链表与队列 | 41 | 6106 |
| 完成 | `Advanced_Vulkan_Compute/06_Advanced_Data_Structures/04_device_addressable_buffers` | Device-Addressable Buffers: Pointer-like Flexibility | 设备可寻址缓冲区：类似指针的灵活性 | 27 | 4006 |
| 完成 | `Advanced_Vulkan_Compute/07_GPU_Driven_Pipelines/01_introduction` | Indirect Dispatch and GPU-Driven Pipelines | 间接分发与 GPU 驱动的管线 | 20 | 2607 |
| 完成 | `Advanced_Vulkan_Compute/07_GPU_Driven_Pipelines/02_indirect_dispatch` | Indirect Dispatch: Building Parameters on the GPU | 间接分发：在 GPU 上构建参数 | 33 | 3276 |
| 完成 | `Advanced_Vulkan_Compute/07_GPU_Driven_Pipelines/03_gpu_side_command_generation` | GPU-Side Command Generation: Autonomous Execution | GPU 一侧的命令生成：自主执行 | 23 | 2632 |
| 完成 | `Advanced_Vulkan_Compute/07_GPU_Driven_Pipelines/04_multi_draw_indirect_mdi` | Multi-Draw Indirect (MDI): Bridging Compute to Graphics | 多次间接绘制（MDI）：连接计算与图形 | 20 | 2918 |
| 完成 | `Advanced_Vulkan_Compute/08_Asynchronous_Compute/01_introduction` | Asynchronous Compute Orchestration | 异步计算编排 | 11 | 3125 |
| 完成 | `Advanced_Vulkan_Compute/08_Asynchronous_Compute/02_concurrent_execution` | Concurrent Execution and Synchronization 2 | 并发执行与同步 2 | 19 | 4647 |
| 完成 | `Advanced_Vulkan_Compute/08_Asynchronous_Compute/03_timeline_semaphores` | Timeline Semaphores: Unified Synchronization | 时间线信号量：统一的同步 | 20 | 3417 |
| 完成 | `Advanced_Vulkan_Compute/08_Asynchronous_Compute/04_queue_priority` | Queue Priority: Managing Latency-Critical Workloads | 队列优先级：管理对延迟敏感的工作负载 | 17 | 3989 |
| 完成 | `Advanced_Vulkan_Compute/09_Specialized_Math/01_introduction` | Cooperative Matrices and Specialized Math | 协作矩阵与专门化的数学运算 | 6 | 2049 |
| 完成 | `Advanced_Vulkan_Compute/09_Specialized_Math/02_cooperative_matrices` | Working with Cooperative Matrices | 使用协作矩阵 | 29 | 5060 |
| 完成 | `Advanced_Vulkan_Compute/09_Specialized_Math/03_mixed_precision` | Mastering Mixed Precision: FP16 and Int8 | 掌握混合精度：FP16 与 Int8 | 29 | 4084 |
| 完成 | `Advanced_Vulkan_Compute/10_Performance_Optimization/01_introduction` | Performance Auditing and Optimization | 性能审计与优化 | 15 | 2971 |
| 完成 | `Advanced_Vulkan_Compute/10_Performance_Optimization/02_instruction_throughput` | Analyzing Instruction Throughput: Compute-Bound vs. Memory-Bound | 分析指令吞吐量：计算受限与内存受限 | 29 | 4097 |
| 完成 | `Advanced_Vulkan_Compute/10_Performance_Optimization/03_divergence_audit` | The Divergence Audit: Identifying and Refactoring Branch Divergence | 分歧审计：识别并重构分支分歧 | 23 | 4010 |
| 完成 | `Advanced_Vulkan_Compute/11_Diagnostics_and_Refinement/01_introduction` | Diagnostics and AI-Assisted Compute Refinement: Introduction | 诊断与 AI 辅助的计算改进：简介 | 15 | 3221 |
| 完成 | `Advanced_Vulkan_Compute/11_Diagnostics_and_Refinement/02_compute_validation` | Compute Validation and GPU-Assisted Debugging | 计算验证与 GPU 辅助调试 | 27 | 2990 |
| 完成 | `Advanced_Vulkan_Compute/11_Diagnostics_and_Refinement/03_assistant_led_optimization` | AI-Assisted Optimization and Refinement | AI 辅助优化与改进 | 34 | 4695 |
| 完成 | `Advanced_Vulkan_Compute/12_Mobile_and_Embedded_Compute/01_introduction` | Mobile and Embedded Compute: Introduction | 移动与嵌入式计算：简介 | 20 | 4208 |
| 完成 | `Advanced_Vulkan_Compute/12_Mobile_and_Embedded_Compute/02_android_compute` | Compute on Android | Android 上的计算 | 99 | 14282 |
| 完成 | `Advanced_Vulkan_Compute/12_Mobile_and_Embedded_Compute/03_mobile_optimization` | Optimizing for Mobile GPUs | 针对移动 GPU 的优化 | 47 | 8220 |
| 完成 | `Advanced_Vulkan_Compute/12_Mobile_and_Embedded_Compute/04_embedded_beyond_mobile` | Beyond Mobile: Embedded and Headless Compute | 超越移动端：嵌入式与无头计算 | 142 | 18233 |
| 完成 | `Advanced_Vulkan_Compute/conclusion` | Advanced Vulkan Compute: Conclusion | Vulkan 计算进阶：总结 | 35 | 5142 |

### 同步 2（Synchronization 2）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `Synchronization/introduction` | Synchronization 2: Mastering the GPU/CPU Handshake | 同步 2：掌握 GPU/CPU 握手 | 37 | 6470 |
| 完成 | `Synchronization/Anatomy_of_a_Dependency/01_introduction` | Anatomy of a Dependency: Introduction | 依赖的剖析：简介 | 14 | 2243 |
| 完成 | `Synchronization/Anatomy_of_a_Dependency/02_execution_vs_memory` | Execution vs. Memory Dependencies | 执行依赖与内存依赖 | 32 | 7484 |
| 完成 | `Synchronization/Anatomy_of_a_Dependency/03_sync2_advantage` | The Synchronization 2 Advantage | 同步 2 的优势 | 43 | 7328 |
| 完成 | `Synchronization/Anatomy_of_a_Dependency/04_refined_pipeline_stages` | Refined Pipeline Stages: Precision is Performance | 精细化的管线阶段：精确即性能 | 24 | 4378 |
| 完成 | `Synchronization/Anatomy_of_a_Dependency/05_conclusion` | Anatomy of a Synchronization Dependency: Conclusion | 依赖的剖析：总结 | 13 | 1792 |
| 完成 | `Synchronization/Pipeline_Barriers_Transitions/01_introduction` | Pipeline Barriers and Layout Transitions: The Core Loop | 管线屏障与布局转换：核心循环 | 9 | 2252 |
| 完成 | `Synchronization/Pipeline_Barriers_Transitions/02_image_barrier` | The Image Barrier: Implementing vk::ImageMemoryBarrier2 | 图像屏障：实现 vk::ImageMemoryBarrier2 | 30 | 6159 |
| 完成 | `Synchronization/Pipeline_Barriers_Transitions/03_queue_family_ownership` | Queue Family Ownership: The Handshake | 队列族所有权：握手 | 21 | 3742 |
| 完成 | `Synchronization/Pipeline_Barriers_Transitions/04_global_vs_local_barriers` | Global vs. Local Barriers: Precision and Performance | 全局屏障与局部屏障：精度与性能 | 21 | 3850 |
| 完成 | `Synchronization/Timeline_Semaphores/01_introduction` | Timeline Semaphores: The Master Clock | 时间线信号量：主时钟 | 16 | 2830 |
| 完成 | `Synchronization/Timeline_Semaphores/02_unifying_sync` | Unifying Synchronization: Replacing Fences and Binary Semaphores | 统一同步：替换栅栏与二值信号量 | 18 | 2633 |
| 完成 | `Synchronization/Timeline_Semaphores/03_monotonic_counter` | The Monotonic Counter: Tracking Global Progress | 单调计数器：跟踪全局进度 | 26 | 3406 |
| 完成 | `Synchronization/Timeline_Semaphores/04_wait_before_signal` | Wait-Before-Signal Submission: Decoupling Execution | 先等后发提交：解耦执行 | 18 | 3369 |
| 完成 | `Synchronization/Frame_in_Flight/01_introduction` | Frame-in-Flight Architecture: The Heartbeat of Your Engine | 在途帧架构：引擎的心跳 | 16 | 2770 |
| 完成 | `Synchronization/Frame_in_Flight/02_managing_concurrent_frames` | Managing Concurrent Frames: Rebuilding the Main Loop | 管理并发帧：重构主循环 | 23 | 2816 |
| 完成 | `Synchronization/Frame_in_Flight/03_resource_lifetimes` | Resource Lifetimes: Safe Reuse Without deviceWaitIdle() | 资源生命周期：无需 deviceWaitIdle() 的安全复用 | 19 | 2686 |
| 完成 | `Synchronization/Async_Compute_Overlap/01_introduction` | Asynchronous Compute & Execution Overlap: Parallelizing the GPU | 异步计算与执行重叠：让 GPU 并行工作 | 15 | 2665 |
| 完成 | `Synchronization/Async_Compute_Overlap/02_maximizing_throughput` | Maximizing Throughput: Identifying Overlap Candidates | 最大化吞吐量：识别重叠候选 | 26 | 4713 |
| 完成 | `Synchronization/Async_Compute_Overlap/03_async_post_processing` | Async Post-Processing: Parallelizing Frame End and Start | 异步后处理：并行化帧尾与帧首 | 26 | 4063 |
| 完成 | `Synchronization/Async_Compute_Overlap/04_bubble_problem` | The Bubble Problem: Finding and Fixing Stalls | 气泡问题：发现并修复停顿 | 17 | 2841 |
| 完成 | `Synchronization/Transfer_Queues_Streaming/01_introduction` | Transfer Queues & Asset Streaming Sync: Non-Blocking Uploads | 传输队列与资产流送同步：非阻塞上传 | 18 | 2632 |
| 完成 | `Synchronization/Transfer_Queues_Streaming/02_non_blocking_uploads` | Non-Blocking Data Uploads: Utilizing the Dedicated Transfer Queue | 非阻塞数据上传：利用专用传输队列 | 21 | 3379 |
| 完成 | `Synchronization/Transfer_Queues_Streaming/03_staging_sync` | Staging Synchronization: Coordinating Graphics and Transfer | 暂存同步：协调图形与传输 | 22 | 3544 |
| 完成 | `Synchronization/Dynamic_Rendering_Sync/01_introduction` | Synchronization in Dynamic Rendering: A Pass-less World | 动态渲染中的同步：无通道的世界 | 14 | 2729 |
| 完成 | `Synchronization/Dynamic_Rendering_Sync/02_subpass_replacement` | Subpass Replacement: Syncing Without the Pass | 子通道替代：无通道的同步 | 21 | 3032 |
| 完成 | `Synchronization/Dynamic_Rendering_Sync/03_local_read_sync` | Local Read Sync: On-Tile Efficiency with Dynamic Rendering | 本地读取同步：动态渲染下的瓦片上效率 | 13 | 1925 |
| 完成 | `Synchronization/Host_Image_Copies_Memory_Sync/01_introduction` | Host Image Copies & Memory Mapped Sync: Direct Access | 主机图像复制与内存映射同步：直接访问 | 16 | 2765 |
| 完成 | `Synchronization/Host_Image_Copies_Memory_Sync/02_cpu_to_image_access` | Direct CPU-to-Image Access: Utilizing Host Image Copies | CPU 到图像的直接访问：利用主机图像复制 | 19 | 3027 |
| 完成 | `Synchronization/Host_Image_Copies_Memory_Sync/03_visibility_flushes` | Visibility & Flushes: Mastering Coherency | 可见性与刷新：掌握一致性 | 15 | 2393 |
| 完成 | `Synchronization/Synchronization_Validation/01_introduction` | Debugging with Synchronization Validation: Finding Your Hazards | 用同步验证调试：找出你的冒险 | 17 | 2677 |
| 完成 | `Synchronization/Synchronization_Validation/02_validation_layer` | The Validation Layer: Configuring Your Environment | 验证层：配置你的环境 | 19 | 3130 |
| 完成 | `Synchronization/Synchronization_Validation/03_interpreting_vuids` | Interpreting VUIDs: Deciphering Your Hazard Errors | 解读 VUID：破译你的冒险错误 | 18 | 2336 |
| 完成 | `Synchronization/Profiling_Optimization/01_introduction` | Profiling, Batching, and Optimization: Squeezing the GPU | 性能分析、合批与优化：榨干 GPU | 16 | 2579 |
| 完成 | `Synchronization/Profiling_Optimization/02_barrier_batching` | Barrier Batching: Consolidating Your Synchronization | 屏障合批：整合你的同步 | 19 | 3156 |
| 完成 | `Synchronization/Profiling_Optimization/03_visualizing_stalls` | Visualizing Stalls: Finding Your Pipeline Bubbles | 停顿可视化：找出你的管线气泡 | 19 | 2582 |

### glTF 进阶：高性能角色管线（Advanced glTF: High-Performance Character Pipelines）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `Advanced_glTF/introduction` | Advanced glTF: High-Performance Character Pipelines | glTF 进阶：高性能角色管线 | 48 | 7657 |
| 完成 | `Advanced_glTF/Scene_Graph_Hierarchy/01_introduction` | The Scene Graph & Transform Hierarchy | 场景图与变换层级 | 21 | 4214 |
| 完成 | `Advanced_glTF/Scene_Graph_Hierarchy/02_engine_expansion` | The Engine Expansion: Optimizing the Scene Graph | 引擎扩展：优化场景图 | 39 | 6807 |
| 完成 | `Advanced_glTF/Scene_Graph_Hierarchy/03_physics_syncing` | Physics Syncing: The Animation-Physics Link | 物理同步：动画与物理的关联 | 44 | 8564 |
| 完成 | `Advanced_glTF/Scene_Graph_Hierarchy/04_metadata_and_physics_extras` | Metadata & Physics Extras: Automating the Pipeline | 元数据与物理 extras：管线自动化 | 32 | 5172 |
| 完成 | `Advanced_glTF/Scene_Graph_Hierarchy/05_conclusion` | Conclusion: A Foundation for Characters | 总结：角色的基础 | 16 | 2678 |
| 完成 | `Advanced_glTF/Skeletal_Compute_Skinning/01_introduction` | Advanced Skeletal & Compute Skinning | 骨骼与计算蒙皮进阶 | 19 | 5425 |
| 完成 | `Advanced_glTF/Skeletal_Compute_Skinning/02_skinning_math` | The Mathematics of Skinning | 蒙皮的数学 | 43 | 9136 |
| 完成 | `Advanced_glTF/Skeletal_Compute_Skinning/03_compute_skinning` | The Compute Skinning Pipeline | 计算蒙皮管线 | 44 | 6827 |
| 完成 | `Advanced_glTF/Skeletal_Compute_Skinning/04_shared_vertex_buffer` | Skin Once, Use Everywhere | 一次蒙皮，处处使用 | 43 | 7193 |
| 完成 | `Advanced_glTF/Skeletal_Compute_Skinning/05_interpolation_blending` | Interpolation & Blending | 插值与混合 | 43 | 7114 |
| 完成 | `Advanced_glTF/Skeletal_Compute_Skinning/06_conclusion` | Skeletal & Compute Skinning: Conclusion | 骨骼与计算蒙皮：总结 | 23 | 6322 |
| 完成 | `Advanced_glTF/Physics_Integration/01_introduction` | Physics Integration: Colliders & Ragdolls | 物理集成：碰撞体与布娃娃 | 23 | 5027 |
| 完成 | `Advanced_glTF/Physics_Integration/02_bone_proxy_colliders` | Bone Proxy Colliders | 骨骼代理碰撞体 | 30 | 6392 |
| 完成 | `Advanced_glTF/Physics_Integration/03_constraints_and_joint_limits` | Constraints & Joint Limits | 约束与关节限制 | 32 | 6881 |
| 完成 | `Advanced_glTF/Physics_Integration/04_ragdoll_handoff` | The Ragdoll Handoff | 布娃娃交接 | 34 | 7466 |
| 完成 | `Advanced_glTF/Physics_Integration/05_self_collision_filtering` | Self-Collision Filtering | 自碰撞过滤 | 29 | 5947 |
| 完成 | `Advanced_glTF/Physics_Integration/06_conclusion` | Physics Integration: Conclusion | 物理集成：总结 | 18 | 5859 |
| 完成 | `Advanced_glTF/Procedural_Animation_IK/01_introduction` | Procedural Animation & Inverse Kinematics | 程序化动画与逆向运动学 | 15 | 4854 |
| 完成 | `Advanced_glTF/Procedural_Animation_IK/02_ccd_ik` | Cyclic Coordinate Descent IK | 循环坐标下降（CCD）IK | 26 | 6154 |
| 完成 | `Advanced_glTF/Procedural_Animation_IK/03_fabrik` | FABRIK: Forward And Backward Reaching IK | FABRIK：前向与后向到达 IK | 33 | 6140 |
| 完成 | `Advanced_glTF/Procedural_Animation_IK/04_foot_placement` | Foot Placement on Uneven Terrain | 不平地形上的脚步贴合 | 28 | 5877 |
| 完成 | `Advanced_glTF/Procedural_Animation_IK/05_look_at` | Look-At Controllers | look-at 控制器 | 27 | 5398 |
| 完成 | `Advanced_glTF/Procedural_Animation_IK/06_physics_driven_lean` | Physics-Driven Procedural Lean | 物理驱动的程序化倾斜 | 34 | 6346 |
| 完成 | `Advanced_glTF/Procedural_Animation_IK/07_conclusion` | Procedural Animation: Summary & What’s Next | 程序化动画：小结与下一步 | 19 | 6273 |
| 完成 | `Advanced_glTF/Morph_Targets_Facial_Animation/01_introduction` | Morph Targets & Facial Animation | 变形目标与面部动画 | 21 | 5875 |
| 完成 | `Advanced_glTF/Morph_Targets_Facial_Animation/02_shape_key_ingestion` | Shape Key Ingestion: Parsing Morph Targets from glTF | 形态键读取：从 glTF 解析变形目标 | 23 | 4363 |
| 完成 | `Advanced_glTF/Morph_Targets_Facial_Animation/03_bindless_morph_buffers` | Bindless Morph Buffers & Compute Integration | 无绑定变形目标缓冲区与计算集成 | 37 | 7014 |
| 完成 | `Advanced_glTF/Morph_Targets_Facial_Animation/04_conclusion` | Morph Targets: Summary & What’s Next | 变形目标：小结与下一步 | 20 | 5343 |
| 完成 | `Advanced_glTF/Tooling_Production_Pipeline/01_introduction` | Tooling & The Production Pipeline | 工具链与制作流程 | 7 | 2404 |
| 完成 | `Advanced_glTF/Tooling_Production_Pipeline/02_blender_workflow` | Blender-to-Vulkan Workflow | Blender 到 Vulkan 的工作流 | 46 | 7612 |
| 完成 | `Advanced_glTF/Tooling_Production_Pipeline/03_validation` | Validation: The Khronos glTF-Validator | 校验：Khronos glTF-Validator | 35 | 5221 |
| 完成 | `Advanced_glTF/Tooling_Production_Pipeline/04_gltf_viewer_audit` | glTF Viewer Audit: Establishing Ground Truth | glTF 查看器审计：建立事实依据（ground truth） | 24 | 7235 |
| 完成 | `Advanced_glTF/Tooling_Production_Pipeline/05_conclusion` | Tooling: Summary & What’s Next | 工具链：小结与下一步 | 17 | 3926 |
| 完成 | `Advanced_glTF/Debugging_Visual_Auditing/01_introduction` | Debugging & Visual Auditing | 调试与可视化审查 | 7 | 2258 |
| 完成 | `Advanced_glTF/Debugging_Visual_Auditing/02_debug_drawers` | Debug Drawers: Visualizing Physics and Skeleton | 调试绘制器：可视化物理与骨架 | 22 | 3010 |
| 完成 | `Advanced_glTF/Debugging_Visual_Auditing/03_skinning_heatmaps` | Skinning Heatmaps: Visualizing Weight Painting | 蒙皮热力图：可视化权重绘制 | 28 | 5494 |
| 完成 | `Advanced_glTF/Debugging_Visual_Auditing/04_renderdoc_analysis` | RenderDoc Analysis: Inspecting the Compute Skinning Output | RenderDoc 分析：查看计算蒙皮输出 | 25 | 5551 |
| 完成 | `Advanced_glTF/Debugging_Visual_Auditing/05_conclusion` | Debugging: Summary & Series Conclusion | 调试：小结与系列总结 | 19 | 5234 |
| 完成 | `Advanced_glTF/appendix_types` | Appendix: Common Types Reference | 附录：常用类型参考 | 10 | 260 |

### 机器学习推理（Machine Learning Inference）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `ML_Inference/introduction` | Machine Learning Inference with Vulkan: Introduction | 使用 Vulkan 进行机器学习推理：简介 | 71 | 13813 |
| 完成 | `ML_Inference/ML_Inference_Pipeline/01_introduction` | ML Inference Pipeline: Introduction | 机器学习推理流程：简介 | 42 | 10883 |
| 完成 | `ML_Inference/ML_Inference_Pipeline/02_what_is_machine_learning` | What Is Machine Learning? | 什么是机器学习？ | 48 | 10472 |
| 完成 | `ML_Inference/ML_Inference_Pipeline/03_neural_networks_fundamentals` | Neural Networks Fundamentals | 神经网络基础 | 267 | 44155 |
| 完成 | `ML_Inference/ML_Inference_Pipeline/04_inference_explained` | Inference Explained | 详解推理 | 230 | 44971 |
| 完成 | `ML_Inference/ML_Inference_Pipeline/05_transfer_learning` | Transfer Learning | 迁移学习 | 274 | 40699 |
| 完成 | `ML_Inference/ML_Inference_Pipeline/06_model_formats` | Model Formats | 模型格式 | 274 | 27568 |
| 完成 | `ML_Inference/ML_Inference_Pipeline/07_mental_model_gpu_execution` | Mental Model: GPU Execution | 心智模型：GPU 的执行方式 | 77 | 15655 |
| 完成 | `ML_Inference/Third_Party_Libraries/01_introduction` | Integrating Third-Party ML Libraries: Introduction | 集成第三方机器学习库：简介 | 65 | 14368 |
| 完成 | `ML_Inference/Third_Party_Libraries/02_onnx_runtime` | ONNX Runtime | ONNX Runtime | 148 | 14500 |
| 完成 | `ML_Inference/Third_Party_Libraries/03_tensorflow_lite` | TensorFlow Lite | TensorFlow Lite | 153 | 21562 |
| 完成 | `ML_Inference/Third_Party_Libraries/04_pytorch_mobile` | PyTorch Mobile | PyTorch Mobile | 164 | 18009 |
| 完成 | `ML_Inference/Third_Party_Libraries/05_directml` | DirectML | DirectML | 160 | 18370 |
| 完成 | `ML_Inference/Third_Party_Libraries/06_integration_patterns` | Integration Patterns | 集成模式 | 167 | 19785 |
| 完成 | `ML_Inference/Third_Party_Libraries/07_gpu_resource_sharing` | GPU Resource Sharing | GPU 资源共享 | 133 | 17109 |
| 完成 | `ML_Inference/Third_Party_Libraries/08_data_transfer_optimization` | Data Transfer Optimization | 数据传输优化 | 176 | 18585 |
| 完成 | `ML_Inference/Third_Party_Libraries/09_practical_examples` | Practical Examples | 实际示例 | 101 | 12030 |
| 完成 | `ML_Inference/Third_Party_Libraries/10_choosing_library` | Choosing the Right Library | 选择合适的库 | 253 | 19577 |
| 完成 | `ML_Inference/Third_Party_Libraries/11_ML_Compilers` | ML Compilers: Overview and When to Use Them | 机器学习编译器：概览与使用时机 | 44 | 6324 |
| 完成 | `ML_Inference/Third_Party_Libraries/12_iree` | IREE (OpenXLA): Ahead‑of‑Time and JIT Compilation for ML | IREE（OpenXLA）：面向机器学习的提前编译与即时编译 | 109 | 14259 |
| 完成 | `ML_Inference/Third_Party_Libraries/13_apache_tvm` | Apache TVM: End‑to‑End Compiler Stack | Apache TVM：端到端编译器栈 | 39 | 5963 |
| 完成 | `ML_Inference/Third_Party_Libraries/14_mojo_max` | Mojo / MAX: Compiler‑Driven Inference from Modular | Mojo / MAX：Modular 公司的编译器驱动推理 | 30 | 5559 |
| 完成 | `ML_Inference/Third_Party_Libraries/15_openxla` | OpenXLA: XLA, StableHLO, and Where Vulkan Fits | OpenXLA：XLA、StableHLO，以及 Vulkan 的用武之地 | 28 | 4228 |
| 完成 | `ML_Inference/Third_Party_Libraries/16_choosing_compiler` | Choosing the Right ML Compiler | 选择合适的机器学习编译器 | 25 | 4347 |
| 完成 | `ML_Inference/Vulkan_Compute_for_ML/01_introduction` | Vulkan Compute for ML: Introduction | 面向机器学习的 Vulkan 计算：简介 | 45 | 9591 |
| 完成 | `ML_Inference/Vulkan_Compute_for_ML/02_compute_pipeline_review` | Vulkan Compute Pipeline Review | Vulkan 计算管线回顾 | 107 | 11529 |
| 完成 | `ML_Inference/Vulkan_Compute_for_ML/03_element_wise_operations` | Element-Wise Operations | 逐元素运算 | 136 | 14490 |
| 完成 | `ML_Inference/Vulkan_Compute_for_ML/04_matrix_operations` | Matrix Operations | 矩阵运算 | 113 | 11311 |
| 完成 | `ML_Inference/Vulkan_Compute_for_ML/05_data_management` | Data Management | 数据管理 | 129 | 8046 |
| 完成 | `ML_Inference/Vulkan_Compute_for_ML/06_synchronization` | Synchronization | 同步 | 103 | 9211 |
| 完成 | `ML_Inference/Vulkan_Compute_for_ML/07_vector_addition_example` | Vector Addition Example | 向量加法示例 | 102 | 7793 |
| 完成 | `ML_Inference/Building_the_Inference_Engine/01_introduction` | Introduction to Building an Inference Engine | 构建推理引擎：简介 | 37 | 5579 |
| 完成 | `ML_Inference/Building_the_Inference_Engine/02_hardcoded_forward_prop` | Hardcoded Forward Propagation | 硬编码的前向传播 | 68 | 7120 |
| 完成 | `ML_Inference/Building_the_Inference_Engine/03_from_hardcoded_to_flexible` | From Hardcoded to Flexible | 从硬编码到灵活通用 | 62 | 5135 |
| 完成 | `ML_Inference/Building_the_Inference_Engine/04_model_representation` | Model Representation | 模型的表示 | 43 | 4656 |
| 完成 | `ML_Inference/Building_the_Inference_Engine/05_model_formats_as_input` | Model Formats as Input | 以模型格式作为输入 | 39 | 7955 |
| 完成 | `ML_Inference/Building_the_Inference_Engine/06_nnef_introduction` | NNEF Introduction | NNEF 简介 | 30 | 6595 |
| 完成 | `ML_Inference/Building_the_Inference_Engine/07_putting_it_together` | Putting It Together | 把它们组装起来 | 82 | 5720 |
| 完成 | `ML_Inference/Debugging_and_Performance/01_introduction` | Debugging and Performance: The Art of Verification and Speed | 调试与性能：验证与提速的艺术 | 36 | 6364 |
| 完成 | `ML_Inference/Debugging_and_Performance/02_debugging_vulkan_compute` | Debugging Vulkan Compute for ML: Taming the Explicit | 调试面向机器学习的 Vulkan 计算：驯服显式 API | 93 | 9530 |
| 完成 | `ML_Inference/Debugging_and_Performance/03_verifying_correctness` | Verifying ML Correctness: The Hunt for Numerical Truth | 验证机器学习的正确性：追求数值真相 | 95 | 9126 |
| 完成 | `ML_Inference/Debugging_and_Performance/04_performance_profiling` | Performance Profiling: Mastering the Roofline | 性能分析：掌握屋顶线模型 | 63 | 7116 |
| 完成 | `ML_Inference/Debugging_and_Performance/05_optimization_techniques` | Optimization Techniques: Squeezing the Silicon | 优化技术：榨干芯片的性能 | 57 | 5634 |
| 完成 | `ML_Inference/Desktop_Applications/01_introduction` | Desktop Applications | 桌面应用 | 49 | 9807 |
| 完成 | `ML_Inference/Desktop_Applications/02_image_classification` | Image Classification: From MNIST to CNNs | 图像分类：从 MNIST 到 CNN | 230 | 25791 |
| 完成 | `ML_Inference/Desktop_Applications/03_practical_implementation` | CPU Baseline Implementation | CPU 基线实现 | 82 | 7205 |
| 完成 | `ML_Inference/Desktop_Applications/04_ci_render_validation` | CI/CD Render Validation | CI/CD 渲染验证 | 144 | 14563 |
| 完成 | `ML_Inference/Desktop_Applications/05_real_time_camera` | Real-Time Camera Integration | 实时相机集成 | 67 | 8081 |
| 完成 | `ML_Inference/Desktop_Applications/06_rl_automated_exploration` | Reinforcement Learning for Automated Exploration | 用强化学习进行自动探索 | 86 | 8755 |
| 完成 | `ML_Inference/Desktop_Applications/07_ray_tracing_optimization` | Ray Tracing Optimization: Denoising and Adaptive Sampling | 光线追踪优化：降噪与自适应采样 | 321 | 42585 |
| 完成 | `ML_Inference/Desktop_Applications/08_future_directions` | Future Directions: GANs, DLSS, and Beyond | 未来方向：GAN、DLSS 及更多 | 47 | 7176 |
| 完成 | `ML_Inference/Advanced_Topics/01_introduction` | Advanced Topics: The Path to Production | 进阶主题：走向生产环境 | 47 | 8162 |
| 完成 | `ML_Inference/Advanced_Topics/02_quantization_strategies` | Quantization Strategies: Mastering the Bit-Budget | 量化策略：掌握比特预算 | 161 | 17629 |
| 完成 | `ML_Inference/Advanced_Topics/03_vendor_optimizations` | Vendor-Specific Optimizations: Squeezing the Last Drop | 厂商特定优化：榨取最后的性能 | 113 | 12259 |
| 完成 | `ML_Inference/Advanced_Topics/04_memory_management` | Advanced Memory Management: Breaking the Memory Wall | 进阶内存管理：突破内存墙 | 64 | 7403 |
| 完成 | `ML_Inference/Advanced_Topics/05_model_optimization` | Model Optimization Techniques: Beyond the Code | 模型优化技术：代码之外 | 80 | 9232 |
| 完成 | `ML_Inference/Embedded_Applications/01_introduction` | Embedded Applications: AI at the Edge | 嵌入式应用：边缘 AI | 58 | 10855 |
| 完成 | `ML_Inference/Embedded_Applications/02_cross_compilation` | Cross-Compilation: Building for the ARM Empire | 交叉编译：为 ARM 平台构建 | 89 | 11077 |
| 完成 | `ML_Inference/Embedded_Applications/03_camera_integration` | Camera Integration: The Zero-Copy Pipeline | 相机集成：零拷贝流程 | 91 | 10181 |
| 完成 | `ML_Inference/Embedded_Applications/04_power_optimization` | Power and Thermal Optimization: Managing the Physical Limits | 功耗与散热优化：应对物理极限 | 83 | 10587 |
| 完成 | `ML_Inference/Embedded_Applications/05_complete_example` | Complete Embedded Application: The Smart Wildlife Camera | 完整的嵌入式应用：智能野生动物相机 | 66 | 7696 |
| 完成 | `ML_Inference/Embedded_Applications/06_scene_understanding_openxr` | Scene Understanding: Leveraging Vulkan in the XR Pipeline | 场景理解：在 XR 流程中发挥 Vulkan 的作用 | 77 | 9442 |
| 完成 | `ML_Inference/Embedded_Applications/07_ml_compiler` | ML Compilers on Embedded Devices | 嵌入式设备上的机器学习编译器 | 46 | 7355 |
| 完成 | `ML_Inference/Embedded_Applications/08_nnef_example` | NNEF on Embedded: A Small Example | 嵌入式设备上的 NNEF：一个小示例 | 30 | 4776 |
| 完成 | `ML_Inference/Embedded_Applications/09_conclusion` | Conclusion: The Future of High-Performance ML | 总结：高性能机器学习的未来 | 56 | 8493 |
| 完成 | `ML_Inference/glossary` | Glossary: Machine Learning Inference | 术语表：机器学习推理 | 120 | 11694 |

### OpenXR 与 Vulkan 1.3 空间计算（OpenXR and Vulkan 1.3 Spatial Computing）

| 状态 | 页面 | 原标题 | 中文标题 | 块数 | 待译字符 |
| --- | --- | --- | --- | ---: | ---: |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/introduction` | OpenXR and Vulkan 1.3 Spatial Computing: Introduction | OpenXR 与 Vulkan 1.3 空间计算：简介 | 32 | 5069 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/01_introduction` | The OpenXR-Vulkan 1.3 Handshake: Introduction | OpenXR-Vulkan 1.3 握手：简介 | 15 | 2573 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/02_system_integration` | System Integration | 系统集成 | 31 | 5512 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/03_hardware_alignment_luid` | Hardware Alignment | 硬件对齐 | 30 | 5090 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/04_vulkan_1_3_feature_requirements` | Vulkan 1.3 Feature Requirements | Vulkan 1.3 特性要求 | 31 | 5252 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/02_OpenXR_Vulkan_Handshake/05_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 23 | 3060 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/01_introduction` | Runtime-Owned Swapchains & Image Wrapping: Introduction | 运行时拥有的交换链与图像包装：简介 | 15 | 2362 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/02_external_image_negotiation` | External Image Negotiation | 外部图像协商 | 27 | 4375 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/03_raii_resource_integration` | RAII Resource Integration | RAII 资源集成 | 26 | 3909 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/04_memory_ownership_lifecycle` | Memory Ownership Lifecycle | 内存所有权生命周期 | 32 | 4290 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/03_Runtime_Owned_Swapchains/05_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1514 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/04_Dynamic_Rendering/01_introduction` | Dynamic Rendering for Spatial Views | 空间视图的动态渲染 | 9 | 2017 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/04_Dynamic_Rendering/02_rendering_to_spatial_swapchains` | Rendering into Spatial Swapchains | 渲染到空间交换链 | 18 | 3797 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/04_Dynamic_Rendering/03_stereo_viewport_scissor` | Stereo Viewport & Scissor Management | 立体视口与裁剪矩形管理 | 29 | 5215 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/04_Dynamic_Rendering/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 14 | 1889 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/01_introduction` | The Predictive Frame Loop and Timing Math | 预测帧循环与计时数学 | 15 | 2510 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/02_xr_lifecycle` | The XR Lifecycle | XR 生命周期 | 35 | 4469 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/03_display_time_prediction` | Display Time Prediction | 显示时间预测 | 26 | 4165 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/05_Predictive_Frame_Loop/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 13 | 1461 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/06_Late_Latching/01_introduction` | Late Latching and Timeline Semaphores | 延迟锁定与时间线信号量 | 10 | 2107 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/06_Late_Latching/02_last_second_update` | The Last-Second Update | 最后一刻更新 | 28 | 4200 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/06_Late_Latching/03_implementation` | Late Latching Implementation | 延迟锁定的实现 | 24 | 3689 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/06_Late_Latching/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1524 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/07_Action_Spaces_Input/01_introduction` | Action Spaces and Input-to-Pipeline Flow | 动作空间与从输入到管线的流程 | 7 | 1899 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/07_Action_Spaces_Input/02_openxr_action_system` | The OpenXR Action System | OpenXR 动作系统 | 26 | 3141 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/07_Action_Spaces_Input/03_space_manifolds` | Space Manifolds | 空间流形 | 24 | 3409 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/07_Action_Spaces_Input/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 8 | 1301 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/08_Slang_Spatial_Shaders/01_introduction` | Slang for Spatial Shaders: Single-Pass Stereo and Beyond | 面向空间着色器的 Slang：单通道立体渲染及更多 | 8 | 2205 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/08_Slang_Spatial_Shaders/02_native_multiview` | Native Multiview | 原生多视图 | 26 | 3409 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/08_Slang_Spatial_Shaders/03_slang_architecture` | Slang Architecture for N-View Shaders | N 视图着色器的 Slang 架构 | 23 | 3380 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/08_Slang_Spatial_Shaders/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 14 | 1615 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/09_Quad_Views_Foveated/01_introduction` | Quad-Views and Foveated Rendering: High-Fidelity Spatial Computing | 四视图与注视点渲染：高保真空间计算 | 7 | 2057 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/09_Quad_Views_Foveated/02_primary_stereo_with_insets` | Primary Stereo with Insets | 带内嵌视图的主立体视图 | 22 | 2950 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/09_Quad_Views_Foveated/03_multi_layer_composition` | Multi-Layer Composition | 多层合成 | 26 | 3481 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/09_Quad_Views_Foveated/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1294 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/10_Variable_Rate_Shading/01_introduction` | Variable Rate Shading (VRS) for Peripheral Optimization | 面向周边视野优化的可变速率着色（VRS） | 9 | 2100 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/10_Variable_Rate_Shading/02_fragment_density_control` | Fragment Density Control & VRS | 片元密度控制与 VRS | 22 | 3321 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/10_Variable_Rate_Shading/03_gaze_driven_logic` | Gaze-Driven Logic and Eye-Tracking Telemetry | 注视点驱动的逻辑与眼动追踪遥测 | 25 | 3777 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/10_Variable_Rate_Shading/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1258 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/11_Canted_Displays/01_introduction` | Canted Displays and Asymmetric Frustums | 倾斜式显示器与非对称视锥 | 6 | 1809 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/11_Canted_Displays/02_non_parallel_projections` | Asymmetric Frustums for Canted Displays | 面向倾斜式显示器的非对称视锥 | 23 | 3148 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/11_Canted_Displays/03_viewport_swizzling` | Optimizing Projections with Viewport Swizzling | 用视口重排优化投影 | 14 | 2095 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/11_Canted_Displays/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1370 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/12_CAVE_Architecture/01_introduction` | CAVE Architecture and Multi-GPU Synchronization: Introduction | CAVE 架构与多 GPU 同步：简介 | 15 | 3144 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/12_CAVE_Architecture/02_projector_based_spatial_tech` | Projector-Based Spatial Architecture | 基于投影仪的空间架构 | 27 | 3614 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/12_CAVE_Architecture/03_hardware_sync` | Hardware Synchronization: Swap Groups and Barriers | 硬件同步：交换组与交换屏障 | 19 | 2300 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/12_CAVE_Architecture/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1345 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/13_Warp_and_Blend/01_introduction` | Warp and Blend using Vulkan Compute: Introduction | 用 Vulkan 计算实现扭曲与混合：简介 | 16 | 2845 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/13_Warp_and_Blend/02_geometric_correction` | Geometric Correction & Edge Blending | 几何校正与边缘融合 | 26 | 3501 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/13_Warp_and_Blend/03_post_process_warping` | Post-Process Warping and Lens Distortion | 后处理扭曲与镜头畸变 | 25 | 3321 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/13_Warp_and_Blend/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1255 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/14_LightField_Theory/01_introduction` | Storing the Plenoptic Function | 存储全光函数 | 6 | 2223 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/14_LightField_Theory/02_4d_lightfield_representation` | 4D LightField Representation | 四维光场表示 | 22 | 2960 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/14_LightField_Theory/03_high_density_view_arrays` | High-Density View Arrays | 高密度视图阵列 | 22 | 3064 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/14_LightField_Theory/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 11 | 1348 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/15_Plenoptic_Synthesis/01_introduction` | Generating Views from Sparse Data | 从稀疏数据生成视图 | 6 | 1692 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/15_Plenoptic_Synthesis/02_synthesis_shaders` | Plenoptic Synthesis Shaders | 全光合成着色器 | 24 | 3511 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/15_Plenoptic_Synthesis/03_ray_traced_synthesis` | Ray Traced Synthesis & Microlens Arrays | 光线追踪合成与微透镜阵列 | 26 | 3501 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/15_Plenoptic_Synthesis/04_incorporating_into_the_engine` | Incorporating into the Engine | 接入引擎 | 14 | 1501 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/16_Scene_Understanding/01_introduction` | Scene Understanding: Data Ingestion and Semantic Labels | 场景理解：数据读取与语义标签 | 5 | 1307 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/16_Scene_Understanding/02_environmental_ingestion` | Environmental Ingestion: Scanning the Digital Twin | 环境数据读取：扫描数字孪生 | 25 | 3952 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/16_Scene_Understanding/03_zero_copy_hand_off` | Zero-Copy Hand-off for Sensor Data | 传感器数据的零拷贝交接 | 23 | 3225 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/16_Scene_Understanding/04_incorporating_into_the_engine` | Incorporating Scene Understanding into the Engine | 将场景理解接入引擎 | 14 | 1928 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/01_introduction` | ML Inference with Cooperative Matrices | 使用协作矩阵进行机器学习推理 | 5 | 1324 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/02_on_gpu_inference` | On-GPU Inference with Cooperative Matrices | 使用协作矩阵在 GPU 上推理 | 18 | 2839 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/03_refining_spatial_data` | Refining Spatial Data | 精修空间数据 | 22 | 2886 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/17_ML_Inference_Spatial/04_incorporating_into_the_engine` | Incorporating ML Inference into the Engine | 将机器学习推理接入引擎 | 12 | 1831 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/18_Semantic_Occlusion/01_introduction` | Semantic Occlusion: Depth-Aware Real/Virtual Compositing | 语义遮挡：深度感知的真实 / 虚拟合成 | 5 | 1281 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/18_Semantic_Occlusion/02_ml_driven_segmentation` | ML-Driven Segmentation | 机器学习驱动的分割 | 21 | 3026 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/18_Semantic_Occlusion/03_per_pixel_masking` | Per-Pixel Masking & Stable Compositing | 逐像素遮罩与稳定合成 | 22 | 3235 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/18_Semantic_Occlusion/04_incorporating_into_the_engine` | Incorporating Semantic Occlusion into the Engine | 将语义遮挡接入引擎 | 12 | 1760 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/19_Platform_Divergence/01_introduction` | Platform Divergence: Desktop DirectMode vs. Mobile Tiled/ASW | 平台差异：桌面平台 DirectMode 与移动端瓦片架构 / ASW | 5 | 1390 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/19_Platform_Divergence/02_desktop_high_end` | Desktop High-End: Unleashing the GPU | 桌面高端平台：释放 GPU 的全部实力 | 17 | 3083 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/19_Platform_Divergence/03_mobile_mastery` | Mobile Mastery: Conquering the Thermal Wall | 驾驭移动端：征服散热墙 | 22 | 3453 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/19_Platform_Divergence/04_incorporating_into_the_engine` | Incorporating Platform Divergence into the Engine | 将平台差异接入引擎 | 12 | 1737 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/20_Spatial_Diagnostics_CI_CD/01_introduction` | Advanced Spatial Diagnostics & CI/CD | 高级空间诊断与 CI/CD | 6 | 1502 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/20_Spatial_Diagnostics_CI_CD/02_spatial_debugging` | Spatial Debugging: Peering into the Black Box | 空间调试：窥探黑盒 | 22 | 3452 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/20_Spatial_Diagnostics_CI_CD/03_automated_qa` | Automated QA & Headless CI/CD | 自动化质量保证（QA）与无头 CI/CD | 24 | 3402 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/20_Spatial_Diagnostics_CI_CD/04_incorporating_into_the_engine` | Incorporating Spatial Diagnostics into the Engine | 将空间诊断接入引擎 | 12 | 1723 |
| 完成 | `OpenXR_Vulkan_Spatial_Computing/conclusion` | Conclusion | 总结 | 5 | 792 |
