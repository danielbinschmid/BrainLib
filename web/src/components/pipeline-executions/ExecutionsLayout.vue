<template>
    <div>
        <pagination
            title="Pipeline Executions"
            :items="executions"
            :stringify="stringifyExecution"
            :orderings="executionOrderings"
            :pageSize.sync="executionsPageSize"
        >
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
    private reloadTimer!: number;

    private readonly executionOrderings = [
        {
            name: "Last updated",
            order: (items: Execution[]) => items,
        },
        {
            name: "Id",
            order: (items: Execution[]) =>
                items.sort((a, b) => a.id.localeCompare(b.id)),
        },
    ];

    /**
     * Vue mounted(): https://v3.vuejs.org/api/options-lifecycle-hooks.html#mounted
     */
    private async mounted(): Promise<void> {
        this.getAllExecutions();
        this.reloadTimer = setInterval(this.getAllExecutions, 5000);
    }

    /**
     * Vue beforeDestroy(): https://vuejs.org/v2/api/#beforeDestroy
     */
    private beforeDestroy(): void {
        clearInterval(this.reloadTimer);
    }

    /**
     * Get all pipeline executions.
     */
    private async getAllExecutions(): Promise<void> {
        const currentExecutions = this.executions.reduce((map, execution) => {
            return map.set(execution.id, execution);
        }, new Map<string, Execution>());
        this.executions = ((await getAllPipelineExecutions()) ?? []).map(
            (execution) => ({
                ...execution,
                minimized: currentExecutions.get(execution.id)?.minimized ?? false,
            })
        );
    }

    /**
     * Stringifies a pipeline execution
     */
    private stringifyExecution(execution: Execution): string {
        return execution.id + ": " + execution.executionStatus;
    }

    /**
     * Getter for the page size
     */
    private get executionsPageSize(): number {
        return this.$store.state.persist.executionsPageSize;
    }

    /**
     * Setter for the page size
     */
    private set executionsPageSize(value: number) {
        this.$store.commit("setExecutionsPageSize", value);
    }
}
</script>