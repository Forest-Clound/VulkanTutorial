<!--
captured with html_to_md.py
title: Dynamic Rendering
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 2839 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Dynamic Rendering

## Introduction {#_introduction}

In previous versions of Vulkan, before we could finish creating the pipeline, we needed to tell Vulkan about the framebuffer attachments that would be used while rendering through a render pass object. However, with the introduction of dynamic rendering in Vulkan 1.3, we can now specify this information directly when creating the graphics pipeline and when recording command buffers.

Dynamic rendering simplifies the rendering process by eliminating the need for render pass and framebuffer objects. Instead, we can specify the color, depth, and stencil attachments directly when we begin rendering.

## Pipeline Rendering Create Info {#_pipeline_rendering_create_info}

To use dynamic rendering, we need to specify the formats of the attachments that will be used during rendering. This is done through the `vk::PipelineRenderingCreateInfo` structure when creating the graphics pipeline:

```cpp
vk::PipelineRenderingCreateInfo pipelineRenderingCreateInfo{ .colorAttachmentCount = 1, .pColorAttachmentFormats = &swapChainSurfaceFormat.format };
```

This structure specifies that we’ll be using one color attachment with the format of our swap chain images. We then include this structure in the `vk::StructureChain`, starting with the `vk::GraphicsPipelineCreateInfo` structure:

```cpp
vk::StructureChain<vk::GraphicsPipelineCreateInfo, vk::PipelineRenderingCreateInfo> pipelineCreateInfoChain = {
    {.stageCount          = 2,
     .pStages             = shaderStages,
     .pVertexInputState   = &vertexInputInfo,
     .pInputAssemblyState = &inputAssembly,
     .pViewportState      = &viewportState,
     .pRasterizationState = &rasterizer,
     .pMultisampleState   = &multisampling,
     .pColorBlendState    = &colorBlending,
     .pDynamicState       = &dynamicState,
     .layout              = pipelineLayout,
     .renderPass          = nullptr},
    {.colorAttachmentCount = 1, .pColorAttachmentFormats = &swapChainSurfaceFormat.format}};
```

Note that the `renderPass` parameter is set to `nullptr` because we’re using dynamic rendering instead of a traditional render pass.

## Command Buffer Recording {#_command_buffer_recording}

When recording command buffers, we’ll use the `vk::CommandBuffer::beginRendering` function to start rendering to the specified attachments. We’ll cover this in more detail in the Drawing chapter.

The advantage of dynamic rendering is that it simplifies the rendering process by eliminating the need for render pass and framebuffer objects. It also provides more flexibility by allowing us to change the attachments we’re rendering to without creating new render pass objects.

In the [next chapter](https://docs.vulkan.org/tutorial/latest/03_Drawing_a_triangle/02_Graphics_pipeline_basics/04_Conclusion.html), we’ll put everything together to finally create the graphics pipeline object!

[C++ code](https://docs.vulkan.org/tutorial/latest/_attachments/12_graphics_pipeline_complete.cpp) / [glfw_guard.h](https://docs.vulkan.org/tutorial/latest/_attachments/glfw_guard.h) / [Slang shader](https://docs.vulkan.org/tutorial/latest/_attachments/09_shader_base.slang) / [GLSL Vertex shader](https://docs.vulkan.org/tutorial/latest/_attachments/09_shader_base.vert) / [GLSL Fragment shader](https://docs.vulkan.org/tutorial/latest/_attachments/09_shader_base.frag)
