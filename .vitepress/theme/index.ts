import DefaultTheme from 'vitepress/theme'
import GenerateHtmlTutorial from './GenerateHtmlTutorial.vue'
import type { Theme } from 'vitepress'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('GenerateHtmlTutorial', GenerateHtmlTutorial)
  },
} satisfies Theme
