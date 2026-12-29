"""같은 계산을 Vulkan으로
실행: python src/vk_push.py
그래픽카드가 없어도 SwiftShader가 있으면 돌아가요"""
import subprocess
import numpy as np
import vulkan as vk

subprocess.run('glslangValidator -V src/push.comp '
               '-o results/push.spv',
               shell=True, check=True,
               stdout=subprocess.DEVNULL)

# 1. 시작: 프로그램 등록, 장치 고르기, 줄 서는 곳
app = vk.VkApplicationInfo(
    apiVersion=vk.VK_API_VERSION_1_0)
inst = vk.vkCreateInstance(vk.VkInstanceCreateInfo(
    pApplicationInfo=app), None)
card = vk.vkEnumeratePhysicalDevices(inst)[0]
name = vk.vkGetPhysicalDeviceProperties(card)
print('장치:', name.deviceName)
q = vk.VkDeviceQueueCreateInfo(
    queueFamilyIndex=0, pQueuePriorities=[1.0])
dev = vk.vkCreateDevice(card, vk.VkDeviceCreateInfo(
    pQueueCreateInfos=[q]), None)
queue = vk.vkGetDeviceQueue(dev, 0, 0)


# 2. 창고: 자리를 잡고, 진짜 메모리를 붙인다
def buffer(size):
    b = vk.vkCreateBuffer(dev, vk.VkBufferCreateInfo(
        size=size, usage=vk.
        VK_BUFFER_USAGE_STORAGE_BUFFER_BIT), None)
    need = vk.vkGetBufferMemoryRequirements(dev, b)
    kinds = vk.vkGetPhysicalDeviceMemoryProperties(
        card)
    want = (vk.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT
            | vk.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
    kind = next(
        i for i in range(kinds.memoryTypeCount)
        if need.memoryTypeBits >> i & 1 and
        kinds.memoryTypes[i].propertyFlags & want
        == want)
    mem = vk.vkAllocateMemory(
        dev, vk.VkMemoryAllocateInfo(
            allocationSize=need.size,
            memoryTypeIndex=kind), None)
    vk.vkBindBufferMemory(dev, b, mem, 0)
    return b, np.frombuffer(vk.vkMapMemory(
        dev, mem, 0, size, 0), 'f4')


n = 4096 * 4
z_buf, z = buffer(n * 4)
f_buf, force = buffer(n * 4)
z[:] = np.random.default_rng(0).uniform(0, .05, n)

# 3. 계약서: 0번 자리에 z, 1번 자리에 force
SSBO = vk.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER
CS = vk.VK_SHADER_STAGE_COMPUTE_BIT
layout = vk.vkCreateDescriptorSetLayout(
    dev, vk.VkDescriptorSetLayoutCreateInfo(
        pBindings=[vk.VkDescriptorSetLayoutBinding(
            binding=i, descriptorType=SSBO,
            descriptorCount=1, stageFlags=CS)
            for i in (0, 1)]), None)
pool = vk.vkCreateDescriptorPool(
    dev, vk.VkDescriptorPoolCreateInfo(
        maxSets=1, pPoolSizes=[
            vk.VkDescriptorPoolSize(
                type=SSBO, descriptorCount=2)]), None)
sets = vk.vkAllocateDescriptorSets(
    dev, vk.VkDescriptorSetAllocateInfo(
        descriptorPool=pool, pSetLayouts=[layout]))
writes = [
    vk.VkWriteDescriptorSet(
        dstSet=sets[0], dstBinding=i,
        descriptorCount=1, descriptorType=SSBO,
        pBufferInfo=[vk.VkDescriptorBufferInfo(
            buffer=b, offset=0, range=n * 4)])
    for i, b in enumerate((z_buf, f_buf))]
vk.vkUpdateDescriptorSets(dev, 2, writes, 0, None)

# 4. 공장: 번역한 셰이더를 끼운다
code = open('results/push.spv', 'rb').read()
module = vk.vkCreateShaderModule(
    dev, vk.VkShaderModuleCreateInfo(
        codeSize=len(code), pCode=code), None)
pl = vk.vkCreatePipelineLayout(
    dev, vk.VkPipelineLayoutCreateInfo(
        pSetLayouts=[layout], pPushConstantRanges=[
            vk.VkPushConstantRange(
                stageFlags=CS, offset=0, size=8)]),
    None)
stage = vk.VkPipelineShaderStageCreateInfo(
    stage=CS, module=module, pName='main')
pipe = vk.vkCreateComputePipelines(
    dev, None, 1, [vk.VkComputePipelineCreateInfo(
        stage=stage, layout=pl)], None)[0]

# 5. 주문서: 할 일을 적어서 한꺼번에 낸다
cp = vk.vkCreateCommandPool(
    dev, vk.VkCommandPoolCreateInfo(
        queueFamilyIndex=0), None)
cmd = vk.vkAllocateCommandBuffers(
    dev, vk.VkCommandBufferAllocateInfo(
        commandPool=cp, commandBufferCount=1,
        level=vk.VK_COMMAND_BUFFER_LEVEL_PRIMARY))[0]
BIND = vk.VK_PIPELINE_BIND_POINT_COMPUTE
vk.vkBeginCommandBuffer(
    cmd, vk.VkCommandBufferBeginInfo())
vk.vkCmdBindPipeline(cmd, BIND, pipe)
vk.vkCmdBindDescriptorSets(
    cmd, BIND, pl, 0, 1, sets, 0, None)
const = np.array([(5000., n)],
                 'f4,u4').tobytes()
vk.vkCmdPushConstants(
    cmd, pl, CS, 0, 8, vk.ffi.from_buffer(const))
vk.vkCmdDispatch(cmd, (n + 255) // 256, 1, 1)
vk.vkEndCommandBuffer(cmd)
order = vk.VkSubmitInfo(pCommandBuffers=[cmd])
vk.vkQueueSubmit(queue, 1, [order], None)
vk.vkQueueWaitIdle(queue)

answer = np.maximum(.022 - z, 0) * 5000
print(f'힘: 넘파이와 가장 큰 차이 '
      f'{np.abs(force - answer).max():.0e} N')
