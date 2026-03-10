import DefaultTheme from 'vitepress/theme'
import CodePreview from './CodePreview.vue'
import type { Theme } from 'vitepress'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('CodePreview', CodePreview)
  },
} satisfies Theme
