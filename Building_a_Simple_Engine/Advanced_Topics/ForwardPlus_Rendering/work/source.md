<!--
captured with html_to_md.py
title: Forward+ Rendering in this Sample
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 1688 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Forward+ Rendering in this Sample

Forward+ keeps the forward shading model you already know, but limits the per‑pixel light loop to only the lights that might affect that pixel. It does this by dividing the screen into tiles (and optionally Z‑slices) and building per‑tile light lists with a compute pass.

## What we do {#_what_we_do}

- Depth pre‑pass (optional): populates depth so the compute stage can cull by Z more effectively.
- Compute pass: assigns lights to tiles (and slices) and writes compact lists to SSBOs.
- Main PBR pass: for each pixel, fetch the tile header and iterate only those lights.

## Where to look in code {#_where_to_look_in_code}

- Buffers, per-frame state, and descriptor bindings:
    - `renderer_compute.cpp` and `renderer_resources.cpp` (look for the `ForwardPlusPerFrame` data)
- Compute dispatch and per-frame parameters:
    - `renderer_rendering.cpp`
- Shader-side light list consumption:
    - `shaders/pbr.slang` (Forward+ light loop)

## Tips {#_tips}

- Tune tile size; 16×16 is a reasonable default for 1080p.
- If you pre‑pass depth, use `depthWriteEnable=false` and `depthCompare=Equal` in the subsequent opaque color pass.

## Future work ideas {#_future_work_ideas}

If you want to take this beyond a compact sample:

- Upgrade from 2D tiles to clustered Forward+ (depth slicing and/or logarithmic Z).
- Add a small light “budget” UI and debug visualizations (tile heatmap) behind a development build flag.
- Add shadowing (start with a single directional light shadow map) and extend the tile data to include shadowed light indices.

## What to read next {#_what_to_read_next}

- [Forward+ deferred rendering](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Forward_ForwardPlus_Deferred.html)
- [Rendering Pipeline Overview](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Rendering_Pipeline_Overview.html)
- [Frame Pacing](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Synchronization_2_Frame_Pacing.html)
