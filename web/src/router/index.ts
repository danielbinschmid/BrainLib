import Vue from 'vue'
import VueRouter, { RouteConfig } from 'vue-router'
import Build from '../views/Build.vue'
import Configure from '../views/Configure.vue'
import Loading from '../views/Loading.vue'
import Plots from '../views/Plots.vue'

Vue.use(VueRouter)

const routes: Array<RouteConfig> = [
    {
        path: '/',
        name: 'Build',
        component: Build
    },
    {
        path: '/configure',
        name: 'Configure',
        component: Configure
    },
    {
        path: '/loading',
        name: 'Loading',
        component: Loading
    },
    {
        path: '/plots',
        name: 'Plots',
        component: Plots
    },
]

const router = new VueRouter({
    mode: 'history',
    base: process.env.BASE_URL,
    routes
})

export default router
