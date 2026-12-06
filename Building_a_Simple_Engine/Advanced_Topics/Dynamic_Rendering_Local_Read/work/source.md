<!--
captured with html_to_md.py
title: VK_KHR_dynamic_rendering_local_read — keeping color data in tile memory
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 1825 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# VK_KHR_dynamic_rendering_local_read — keeping color data in tile memory

Dynamic Rendering lets you render without full render passes/subpasses. The `VK_KHR_dynamic_rendering_local_read` feature is a small but handy addition: it allows same‑pass reads from attachments via tile/local memory paths on hardware that supports it.

## Why it matters {#_why_it_matters}

Some post‑lighting effects and resolve‑like steps read the color you just wrote. With this feature, drivers can service those reads from fast on‑chip memory instead of round‑tripping to VRAM.

## How we approach it {#_how_we_approach_it}

- We enable the feature if present and keep codepaths compatible when it isn’t.
- We still end a rendering instance before doing layout transitions. The feature does not allow arbitrary barrier misuse — regular Synchronization 2 rules apply.

## Practical guidance {#_practical_guidance}

- Treat this as an optimization, not a new API surface.
- Keep stage/access masks precise. In this sample we keep transitions outside active rendering for clarity.

## Where to look in the code {#_where_to_look_in_the_code}

- Feature detection and enablement:
    - `renderer_core.cpp` (device feature enable path)
- Dynamic rendering setup + barriers:
    - `renderer_rendering.cpp`
    - `renderer_pipelines.cpp`

## Future work ideas {#_future_work_ideas}

If you want to demonstrate local-read more directly:

- Add a small “same-pass” effect that reads the current color attachment (e.g., a simple local contrast or edge highlight).
- Add a debug HUD that prints whether the feature is enabled on the current device.
- Compare performance with and without local-read on tile-based GPUs (mobile) using a fixed camera path.

## What to read next {#_what_to_read_next}

- [Rendering Pipelne Overview](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Rendering_Pipeline_Overview.html)
- [Synchronization and Streaming](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Synchronization_and_Streaming.html)
- [Frame Pacing](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Synchronization_2_Frame_Pacing.html)
