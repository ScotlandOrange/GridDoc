<template>
  <div class="hp">
    <div class="hp__header">
      <span class="hp__lang">html</span>
      <button class="hp__btn" @click="toggle">
        {{ open ? '&lt;/&gt; 代码' : '▶ 预览' }}
      </button>
    </div>
    <pre v-if="!open" class="hp__code"><code>{{ code }}</code></pre>
    <iframe v-else ref="frame" class="hp__frame" sandbox="allow-scripts allow-same-origin" />
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'

const props = defineProps<{ code: string }>()
const open = ref(false)
const frame = ref<HTMLIFrameElement>()

async function toggle() {
  open.value = !open.value
  if (open.value) {
    await nextTick()
    const doc = frame.value?.contentDocument
    if (!doc) return
    doc.open()
    doc.write(props.code)
    doc.close()
  }
}
</script>

<style scoped>
.hp {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  overflow: hidden;
  margin: 16px 0;
  font-size: 13px;
}

.hp__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 8px 4px 12px;
  background: var(--vp-c-bg-soft);
  border-bottom: 1px solid var(--vp-c-divider);
}

.hp__lang {
  font-size: 11px;
  color: var(--vp-c-text-3);
  font-family: var(--vp-font-family-mono);
}

.hp__btn {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid var(--vp-c-brand-2);
  color: var(--vp-c-brand-1);
  background: transparent;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
  line-height: 1.6;
}

.hp__btn:hover {
  background: var(--vp-c-brand-1);
  color: #fff;
  border-color: var(--vp-c-brand-1);
}

.hp__code {
  margin: 0;
  padding: 16px;
  background: var(--vp-c-bg-alt);
  font-family: var(--vp-font-family-mono);
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
  overflow: auto;
}

.hp__code code {
  background: none;
  padding: 0;
  font-size: inherit;
  color: inherit;
}

.hp__frame {
  display: block;
  width: 100%;
  min-height: 120px;
  border: none;
  background: #fff;
}
</style>
