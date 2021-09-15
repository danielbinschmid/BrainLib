import Vue from 'vue'
import App from './App.vue'
import router from './router/router'
import store from './store'
import vuetify from './plugins/vuetify'
import { BaklavaVuePlugin } from '@baklavajs/plugin-renderer-vue'
import '@baklavajs/plugin-renderer-vue/dist/styles.css'
import '@/plugins/apexcharts'

Vue.config.productionTip = false

Vue.use(BaklavaVuePlugin)

new Vue({
    router,
    store,
    vuetify,
    render: h => h(App)
}).$mount('#app')
