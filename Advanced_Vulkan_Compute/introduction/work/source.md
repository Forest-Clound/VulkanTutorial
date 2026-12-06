<!--
captured with html_to_md.py
title: Advanced Vulkan Compute: The Power of Parallelism
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 4027 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Advanced Vulkan Compute: The Power of Parallelism

## Introduction {#_introduction}

Welcome to the "Advanced Vulkan Compute" tutorial series! This series is designed for developers who have mastered the basics of Vulkan compute shaders and are looking to push the boundaries of what’s possible with modern GPU hardware.

Vulkan is not just a graphics API; it is a powerful, low-level framework for general-purpose GPU programming (GPGPU). While the initial tutorials covered how to dispatch a simple compute shader, this series dives deep into the architecture, memory models, and advanced features that enable high-performance simulations, complex data structures, and heterogeneous execution.

### Beyond the Basics {#_beyond_the_basics}

In a basic compute shader, you might just be multiplying an array of floats. In advanced compute, you are:

- **Orchestrating thousands of threads** to work together on a single problem.
- **Managing memory consistency** to ensure that data written by one thread is safely read by another.
- **Leveraging specialized hardware** like subgroup shuffles and cooperative matrices to bypass slow **VRAM** (Video Random Access Memory).
- **Building GPU-resident data structures** like **BVH** (Bounding Volume Hierarchies) and Octrees that never need to touch the CPU.

To do this effectively, you need more than just a passing knowledge of GLSL or Slang; you need to understand the underlying hardware architecture and the Vulkan execution model.

### What You Will Learn {#_what_you_will_learn}

This tutorial series is organized into several key areas:

1. **Compute Architecture** - Mapping workgroups to Compute Units (CU) and Streaming Multiprocessors (SM), and mastering occupancy.
2. **Memory Models and Consistency** - Understanding the Vulkan Memory Model, shared memory (**LDS** - Local Data Store), and fine-grained synchronization.
3. **Subgroup Operations** - Using cross-invocation communication to avoid VRAM round-trips and maximize **SIMD** (Single Instruction, Multiple Data) throughput.
4. **Heterogeneous Ecosystems** - Running legacy OpenCL C on Vulkan using `clspv` (AOT compiler) and `clvk` (conformant OpenCL 3.0 runtime layered on Vulkan).
5. **Advanced Data Structures** - Moving complex structures like trees and linked lists entirely to the GPU using 64-bit atomics and **BDA** (Buffer Device Address).
6. **GPU-Driven Pipelines** - Moving command generation and workload management entirely to the GPU for autonomous execution.
7. **Asynchronous Orchestration** - Running compute and graphics concurrently using Synchronization 2 and multiple hardware queues.
8. **Advanced Math & Optimization** - Using Cooperative Matrices for linear algebra and auditing kernels for divergence and throughput.
9. **Mobile & Embedded Compute** - Running compute on Android and embedded devices, optimizing for power and bandwidth, and going headless beyond the phone.

### Prerequisites {#_prerequisites}

This series assumes you are comfortable with:

- Standard Vulkan initialization (Instance, Device, Queues).
- Basic Compute Pipelines and Descriptor Sets.
- C++20 and GLSL/Slang shader languages.
- The concepts covered in the [Compute Shader](https://docs.vulkan.org/tutorial/latest/11_Compute_Shader.html) chapter of the main tutorial.

### How to Use This Tutorial {#_how_to_use_this_tutorial}

Each chapter is designed to be self-contained but builds on the concepts of previous ones. We recommend following them in order if you’re new to advanced compute, or jumping to specific sections if you’re looking to solve a particular problem.

Let’s dive into the world of high-performance GPU computing!

## Chapters {#_chapters}

- [The Compute Architecture and Execution Model](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/02_Compute_Architecture/01_introduction.html)
- [Memory Models and Consistency](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/03_Memory_Models/01_introduction.html)
- [Subgroup Operations: The Hidden Power](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/04_Subgroup_Operations/01_introduction.html)
- [Heterogeneous Ecosystem: OpenCL on Vulkan](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/01_introduction.html)
- [Advanced Data Structures on the GPU](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/06_Advanced_Data_Structures/01_introduction.html)
- [Indirect Dispatch and GPU-Driven Pipelines](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/07_GPU_Driven_Pipelines/01_introduction.html)
- [Asynchronous Compute Orchestration](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/08_Asynchronous_Compute/01_introduction.html)
- [Cooperative Matrices and Specialized Math](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/09_Specialized_Math/01_introduction.html)
- [Performance Auditing and Optimization](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/10_Performance_Optimization/01_introduction.html)
- [Diagnostics and AI-Assisted Compute Refinement](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/11_Diagnostics_and_Refinement/01_introduction.html)
- [Mobile and Embedded Compute](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/12_Mobile_and_Embedded_Compute/01_introduction.html)

[Previous: Basic Compute Shaders](https://docs.vulkan.org/tutorial/latest/11_Compute_Shader.html) \| [Next: Compute Architecture](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/02_Compute_Architecture/01_introduction.html)
