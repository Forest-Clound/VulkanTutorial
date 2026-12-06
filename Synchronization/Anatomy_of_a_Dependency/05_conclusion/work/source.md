<!--
captured with html_to_md.py
title: Anatomy of a Synchronization Dependency: Conclusion
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 1626 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Anatomy of a Synchronization Dependency: Conclusion

## Summary {#_summary}

In this chapter, we have deconstructed the fundamental "handshake" that governs all GPU operations. By distinguishing between execution and memory dependencies, we’ve moved beyond simply "making it work" and towards a precise, performant understanding of how to orchestrate the complex parallelism of modern Vulkan.

### Summary of Barrier Types {#_summary_of_barrier_types}

To solidify our understanding, let’s summarize the three primary barrier types used in Synchronization 2:

| Barrier Type | Purpose | Key Structure |
| --- | --- | --- |
| **Global Memory Barrier** | Synchronizes all memory accesses across specified pipeline stages. Use this when you need a broad flush that isn’t tied to a specific resource. | `vk::MemoryBarrier2` |
| **Buffer Memory Barrier** | Provides granular synchronization for a specific range of a `vk::Buffer`. Ideal for compute-to-compute or compute-to-vertex dependencies. | `vk::BufferMemoryBarrier2` |
| **Image Memory Barrier** | The most powerful barrier. Handles execution and memory dependencies while also performing mandatory **Image Layout Transitions**. | `vk::ImageMemoryBarrier2` |

## Final Thoughts {#_final_thoughts}

Every dependency you define is a contract between two operations. By being surgical with your pipeline stages and access flags, you ensure that the GPU spends its time processing data rather than waiting in unnecessary bubbles. Mastering this dependency is the first step towards building high-performance, asynchronous engine architectures.

## Navigation {#_navigation}

Previous: [Refined Pipeline Stages](https://docs.vulkan.org/tutorial/latest/Synchronization/Anatomy_of_a_Dependency/04_refined_pipeline_stages.html) \| Next: [Pipeline Barriers and Transitions](https://docs.vulkan.org/tutorial/latest/Synchronization/Pipeline_Barriers_Transitions/01_introduction.html)
