import Vue from "vue"
import VueRouter, { RouteConfig } from "vue-router"
import Pipelines from "../views/Pipelines.vue"
import Pipeline from "../views/Pipeline.vue"
import Configure from "../views/Configure.vue"
import Executions from "../views/Executions.vue"
import Plots from "../views/Plots.vue"
import Plot from "../views/Plot.vue"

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
        path: "/configure",
        name: "Configure",
        component: Configure
    },
    {
        path: "/executions",
        name: "Executions",
        component: Executions
    },
    {
        path: "/plots",
        name: "Plots",
        component: Plots
    },
    {
        path: "/plots/:id",
        name: "Plot",
        component: Plot
    },
]

const router = new VueRouter({
    mode: "history",
    base: process.env.BASE_URL,
    routes
})

export default router
