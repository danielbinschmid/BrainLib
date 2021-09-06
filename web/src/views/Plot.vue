<template>
    <v-container>
        <div v-if="dataFrame">
            <plots-layout :dataFrame="dataFrame" />
        </div>
    </v-container>
</template>
<script lang="ts">
import Vue from "vue";
import { Component, Watch } from "vue-property-decorator";
import PlotsLayot from "../components/PlotsLayout.vue";
import * as api from "../data/api";
import { getDataFrame, getPipelineExecution } from "../api";

@Component({
    name: "Plot",
    components: {
        PlotsLayot,
    },
})
export default class Plot extends Vue {
    private dataFrame: api.DataFrame | null = null;
    private pipelineExecution: api.PipelineExecution | null = null;

    /**
     * Plot id from route
     */
    private get plotID(): string {
        return this.$route.params.id;
    }

    /**
     * Loads the DataFrame
     */
    @Watch("pipelineExecution.executionStatus")
    private async loadDataFrame(): Promise<void> {
        if (this.pipelineExecution != null) {
            if (typeof this.pipelineExecution.dataFrameID != "undefined") {
                const dataFrame = await getDataFrame(
                    parseInt(this.pipelineExecution.dataFrameID)
                );
                if (dataFrame != undefined) {
                    this.dataFrame = dataFrame;
                }
            }
        }
    }

    /**
     * Loads the PipelineExecution
     */
    private async loadPipelineExecution(): Promise<void> {
        const pipelineExecution = await getPipelineExecution(this.plotID);
        if (pipelineExecution != undefined) {
            this.pipelineExecution != pipelineExecution;
        }
    }

    /**
     * Called on mount, loads the PipelineExecution
     */
    async mounted(): Promise<void> {
        await this.loadPipelineExecution();
    }
}
</script>