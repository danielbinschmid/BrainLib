import Vue from "vue"
import VueRouter, { RouteConfig } from "vue-router"
import Pipelines from "../views/Pipelines.vue"
import Pipeline from "../views/Pipeline.vue"
import Configure from "../views/Configure.vue"
import ConfigureFreeze from "../views/ConfigureFreeze.vue"
import Executions from "../views/Executions.vue"
import Plots from "../views/Plots.vue"

Vue.use(VueRouter)

const routes: Array<RouteConfig> = [
    {
        path: "/",
        name: "BrainLib",
        redirect: "/pipelines"
    },
    {
        path: "/pipelines",
        name: "Pipelines",
        component: Pipelines
    },
    {
        path: "/pipelines/:id",
        name: "Pipeline",
        component: Pipeline
    },
    {
        path: "/pipelines/:id/configure",
        name: "Configure pipeline",
        component: Configure
    },
    {
        path: "/executions",
        name: "Executions",
        component: Executions
    },
    {
        path: "/executions/:id",
        name: "Execution configuration",
        component: ConfigureFreeze
    },
    {
        path: "/plots",
        name: "Plots",
        component: Plots
    },
]

const router = new VueRouter({
    mode: "history",
    base: process.env.BASE_URL,
    routes
})

export default router
