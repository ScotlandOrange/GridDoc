<script setup>
const demo = `<div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
  <span style="color:red;font-weight:bold;">红色文字</span>
  <button style="background:#4a90e2;color:white;padding:4px 12px;border:none;border-radius:4px;cursor:pointer;">蓝色按钮</button>
  <input placeholder="输入框" style="border:1px solid #ccc;padding:4px 8px;border-radius:4px;" />
  <span style="background:#f0f0f0;padding:4px 8px;border-radius:4px;font-size:12px;">标签</span>
</div>`
</script>

# 组件测试

## 单行用法

<GenerateHtmlTutorial code="<button style='color:red;padding:8px 16px;border:1px solid red;border-radius:4px;cursor:pointer;'>红色按钮</button>" />

## 多行用法

<GenerateHtmlTutorial :code="demo" />
