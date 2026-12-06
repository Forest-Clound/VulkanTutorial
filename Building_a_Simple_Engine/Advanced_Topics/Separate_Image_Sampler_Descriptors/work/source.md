<!--
captured with html_to_md.py
title: Separate Image and Sampler Descriptors — when and why
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 1963 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Separate Image and Sampler Descriptors — when and why

Vulkan lets you bind an image view and a sampler either together (combined image sampler) or separately. Combined bindings are simpler to teach and maintain. Separate bindings give you flexibility (e.g., reuse one sampler across many images; change only the sampler states).

In this sample we default to combined image samplers because they keep the descriptor model simple while we’re focused on bigger engine concepts (streaming, synchronization, pass structure).

## Our default {#_our_default}

We prefer combined image samplers in this sample for readability and because most materials don’t swap samplers at runtime.

## When to split {#_when_to_split}

- You want to toggle sampler states (e.g., enable/disable anisotropy) across many textures without updating every descriptor.
- You have a library of sampler objects (point/linear/aniso/wrap/clamp) and want to mix‑and‑match with images.

## Practical guidance {#_practical_guidance}

- Keep layouts small and stable for teaching.
- If you introduce split bindings, document lifetime rules clearly: images and samplers can now change independently.

## Where to look in the code {#_where_to_look_in_the_code}

- Texture and sampler creation:
    - `renderer_resources.cpp`
- Descriptor layouts and bindings:
    - `renderer_pipelines.cpp`
- Descriptor updates at the per-frame safe point:
    - `renderer_rendering.cpp`

## Future work ideas {#_future_work_ideas}

If you want to demonstrate separate image/sampler descriptors concretely:

- Create a small sampler “library” (point/linear/aniso, wrap/clamp) and switch sampler indices from the UI.
- Use shared samplers with a large texture table to reduce descriptor update volume during streaming.
- Add per-material sampler selection (e.g., nearest for pixel art signage).

## What to read next {#_what_to_read_next}

- [Descriptor Indexing UpdateAfterBind](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Descriptor_Indexing_UpdateAfterBind.html)
- [Mipmaps and LOD](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Mipmaps_and_LOD.html)
- [Synchronization and Streaming](https://docs.vulkan.org/tutorial/latest/Building_a_Simple_Engine/Advanced_Topics/Synchronization_and_Streaming.html)
