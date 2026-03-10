<template>
  <div class="code-preview">
    <div class="code-preview__code">
      <slot name="code" />
    </div>
    <div class="code-preview__result">
      <div class="code-preview__result-label">预览</div>
      <slot name="result" />
    </div>
  </div>
</template>

<style scoped>
.code-preview {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  overflow: hidden;
  margin: 16px 0;
}

.code-preview__code {
  border-right: 1px solid var(--vp-c-divider);
  overflow: auto;
}

/* 去掉代码块自带的圆角和外边距，让它贴合容器 */
.code-preview__code :deep(div[class*='language-']) {
  margin: 0;
  border-radius: 0;
  height: 100%;
}

.code-preview__result {
  padding: 16px;
  background: var(--vp-c-bg);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.code-preview__result-label {
  font-size: 12px;
  color: var(--vp-c-text-3);
  font-weight: 500;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

/* 移动端折叠为上下布局 */
@media (max-width: 640px) {
  .code-preview {
    grid-template-columns: 1fr;
  }
  .code-preview__code {
    border-right: none;
    border-bottom: 1px solid var(--vp-c-divider);
  }
}
</style>
