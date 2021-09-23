import Vue from "vue";
import Vuex, { Module } from "vuex";
import VuexPersistence from "vuex-persist";

Vue.use(Vuex);

const state = {
    pipelinesPageSize: 15,
    executionsPageSize: 15,
    plotsPageSize: 15,
};

const vuexPersist = new VuexPersistence<typeof state>({
    storage: window.localStorage,
});

export default new Vuex.Store<typeof state>({
    state: state,
    mutations: {
        setPipelinesPageSize(state, pageSize: number) {
            state.pipelinesPageSize =  pageSize;
        },
        setExecutionsPageSize(state, pageSize: number) {
            state.executionsPageSize =  pageSize;
        },
        setPlotsPageSize(state, pageSize: number) {
            state.plotsPageSize =  pageSize;
        },
    },
    actions: {},
    plugins: [vuexPersist.plugin]
});
