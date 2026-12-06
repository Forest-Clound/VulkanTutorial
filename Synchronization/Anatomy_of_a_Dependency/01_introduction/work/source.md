<!--
captured with html_to_md.py
title: Anatomy of a Dependency: Introduction
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 2047 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Anatomy of a Dependency: Introduction

## Overview {#_overview}

Every Vulkan operation, from a simple color clear to a complex ray-traced reflections pass, lives and breathes by the dependencies we define. In this chapter, we take a deep dive into the core mechanics of how data actually moves through the Vulkan pipeline and why synchronization is about much more than just "setting a bitmask."

![Flowchart showing the stages of a modern Vulkan rendering pipeline](https://docs.vulkan.org/tutorial/latest/_images/images/rendering_pipeline_flowchart.png)

To truly master synchronization, we first need to break down what happens when the GPU processes your commands. We often talk about the GPU as a "massive parallel processor," but what does that mean for data integrity? We’ll start by deconstructing the fundamental differences between **Execution Dependencies** (the "when" of GPU work) and **Memory Dependencies** (the "where" and "visibility" of data).

### What You’ll Learn in This Chapter {#_what_youll_learn_in_this_chapter}

This chapter is designed to move you from "making it work" to "knowing why it works." We’ll explore:

- **The Hardware Perspective**: Understanding why execution barriers alone are not enough to prevent data corruption on modern, multi-cache GPUs.
- **Execution vs. Memory Dependencies**: Learning how to distinguish between stopping a stage and ensuring its data is actually readable by the next one.
- **The Synchronization 2 Advantage**: Why the new `vk::DependencyInfo` and `vk::CmdPipelineBarrier2` are more than just a syntax cleanup—they are a fundamental shift in how we express intent to the driver.
- **Surgical Precision with Pipeline Stages**: Mastering `vk::PipelineStageFlagBits2` and `vk::AccessFlagBits2` to target specific hardware units, ensuring maximum GPU occupancy by avoiding unnecessary pipeline bubbles.

By the end of this chapter, you’ll have a clear understanding of the "handshake" that must occur between any two pieces of GPU work. This foundation is crucial for everything that follows, from simple image layout transitions to complex asynchronous compute architectures.

## Navigation {#_navigation}

Previous: [Introduction](https://docs.vulkan.org/tutorial/latest/Synchronization/introduction.html) \| Next: [Execution vs. Memory Dependencies](https://docs.vulkan.org/tutorial/latest/Synchronization/Anatomy_of_a_Dependency/02_execution_vs_memory.html)
