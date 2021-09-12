<template>
    <div>
        <div class="titlebar my-10">
            <label class="text-h4">Pipeline Executions</label>
        </div>
        <pagination :items="executions">
            <template v-slot:default="{ item }">
                <execution-card :execution="item" />
            </template>
        </pagination>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import Pagination from "../Pagination.vue";
import ExecutionCard from "../pipeline-executions/ExecutionCard.vue";
import { Execution } from "../../data/Execution";
import { getAllPipelineExecutions } from "../../api";

@Component({
    name: "ExecutionsLayout",
    components: {
        Pagination,
        ExecutionCard,
    },
})
export default class ExecutionsLayout extends Vue {
    private executions: Execution[] = [];

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.executions = ((await getAllPipelineExecutions()) ?? []).map(
            (execution) => ({
                ...execution,
                minimized: false,
            })
        );
    }
}
</script>

<style scoped>
.titlebar {
    display: flex;
    align-items: center;
}
</style>