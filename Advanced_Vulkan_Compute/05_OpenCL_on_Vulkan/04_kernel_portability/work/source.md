<!--
captured with html_to_md.py
title: Kernel Portability: OpenCL C for Vulkan
title_source: article heading
lang: en
container: <article> class="doc", 1 <article> elements in the page, 2841 characters of text
warning: 1 elements of navigation, sharing buttons and other site chrome removed
-->

# Kernel Portability: OpenCL C for Vulkan

## Adapting OpenCL C for Vulkan {#_adapting_opencl_c_for_vulkan}

While `clspv` can translate most OpenCL C kernels, not every feature is supported out-of-the-box. To ensure your kernels run correctly on Vulkan, you may need to adopt a "Vulkan-flavored" style of OpenCL C.

This isn’t about rewriting your logic, but rather about being mindful of the differences between the OpenCL and Vulkan memory and execution models.

## Avoiding Physical Pointers {#_avoiding_physical_pointers}

OpenCL C allows you to treat memory like a single, flat address space. Vulkan, however, separates memory into different types (Storage Buffers, Uniform Buffers, LDS, etc.).

When writing kernels for the `clspv` pipeline:

- **Favor Buffers**: Use `__global` pointers for large data arrays and map them to Vulkan Storage Buffers.
- **Be Explicit**: Clearly mark your pointer types (e.g., `global`*,* `local`, `__constant`) so `clspv` can map them to the correct Vulkan memory regions.
- **Avoid Pointer Arithmetic**: While `VK_KHR_variable_pointers` makes arithmetic possible, it can be slow on older hardware. Use array-style indexing (`p[i]`) instead of pointer increments (`*(p + i)`) whenever possible.

## Understanding Synchronization {#_understanding_synchronization}

OpenCL’s `barrier()` is very similar to Vulkan’s `control_barrier`. However, Vulkan is much more explicit about **Memory Consistency** (as we discussed in Chapter 3).

When porting a kernel:

1. **Check Your Scopes**: OpenCL’s `CLK_LOCAL_MEM_FENCE` and `CLK_GLOBAL_MEM_FENCE` correspond to Vulkan’s `Workgroup` and `Device` memory scopes.
2. **Domain Operations**: Ensure that any data shared between workgroups is handled via atomic operations or explicit memory barriers that include the correct memory visibility flags.

## Built-in Variables {#_built_in_variables}

In OpenCL C, you use functions like `get_global_id()` and `get_local_id()`. `clspv` automatically maps these to the equivalent Vulkan built-ins:

- `get_global_id(0)` maps to `gl_GlobalInvocationID.x` (or `SV_DispatchThreadID.x` in Slang)
- `get_local_id(0)` maps to `gl_LocalInvocationID.x` (or `SV_GroupThreadID.x` in Slang)
- `get_group_id(0)` maps to `gl_WorkGroupID.x` (or `SV_GroupID.x` in Slang)

Because of this direct mapping, your kernel’s indexing logic should remain identical.

## Porting Millions of Lines of Code {#_porting_millions_of_lines_of_code}

The real power of this pipeline is its ability to handle legacy code. Many production-grade libraries (like OpenCV or custom physics engines) contain thousands of OpenCL kernels. By following these simple portability guidelines, you can bring these libraries to Vulkan with minimal effort.

In the next section, we’ll explore **clvk**, which takes this a step further by providing a full OpenCL 3.0 API implementation on top of Vulkan.

[Previous: The clspv Pipeline](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/03_clspv_pipeline.html) \| [Next: clvk and Layering](https://docs.vulkan.org/tutorial/latest/Advanced_Vulkan_Compute/05_OpenCL_on_Vulkan/05_clvk_and_layering.html)
