import Vue from "vue";
import Vuex, { Module } from "vuex";
import VuexPersistence from "vuex-persist";

Vue.use(Vuex);

const persistState = {
    pipelinesPageSize: 15,
    executionsPageSize: 15,
    plotsPageSize: 15,
};

const persistModule: Module<typeof persistState, any> = {
    state: persistState,
    mutations: {
        setPipelinesPageSize(state, pageSize: number) {
            state.pipelinesPageSize = pageSize;
        },
        setExecutionsPageSize(state, pageSize: number) {
            state.executionsPageSize = pageSize;
        },
        setPlotsPageSize(state, pageSize: number) {
            state.plotsPageSize = pageSize;
        },
    },
}

const sessionState = {
    pipelinesToDelete: {} as Record<string, boolean>,
    plotsToDelete: {} as Record<string, boolean>,
}

const vuexPersist = new VuexPersistence({
    storage: window.localStorage,
    modules: ["persist"]
});

export default new Vuex.Store<typeof sessionState>({
    state: sessionState,
    mutations: {
        addPipelineToDelete(state, pipeline: string) {
            Vue.set(state.pipelinesToDelete, pipeline, true);
        },
        addPlotToDelete(state, plot: string) {
            Vue.set(state.plotsToDelete, plot, true);
        },
        removePipelineToDelete(state, pipeline: string) {
            Vue.delete(state.pipelinesToDelete, pipeline);
        },
        removePlotToDelete(state, plot: string) {
            Vue.delete(state.plotsToDelete, plot);
        },
    },
    modules: {
        persist: persistModule
    },
    plugins: [vuexPersist.plugin]
});
