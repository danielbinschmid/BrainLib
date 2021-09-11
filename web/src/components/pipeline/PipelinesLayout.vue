<template>
    <div>
        <div class="titlebar">
            <label class="text-h4">Pipelines</label>
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        class="ml-2"
                        color="primary"
                        @click="addPipelineDialog = true"
                        v-bind="attrs"
                        v-on="on"
                    >
                        <v-icon>
                            mdi-plus-circle
                        </v-icon>
                    </v-btn>
                </template>
                <span>Add pipeline</span>
            </v-tooltip>
        </div>
        <br />
        <pagination :items="pipelines">
            <template v-slot:default="{ item }">
                <pipeline-card
                    :pipeline="item"
                    @deletePipeline="deletePipeline"
                />
            </template>
        </pagination>
        <add-pipeline-dialog
            :value="addPipelineDialog"
            @accept="addPipeline"
            @cancel="addPipelineDialog = false"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import PipelineCard from "./PipelineCard.vue";
import AddPipelineDialog from "./AddPipelineDialog.vue";
import Pagination from "../Pagination.vue";
import { addMetaPipeline, deleteMetaPipeline, fixedEncodeURIComponent, getMetaPipelines } from "@/api";
import { MetaPipelineSummary } from "@/data/api";
import { Pipeline } from "@/data/Pipeline";

/**
 * Main component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "PipelinesLayout",
    components: {
        PipelineCard,
        Pagination,
        AddPipelineDialog
    },
})
export default class PipelinesLayout extends Vue {
    //Pipeline variables in general
    private pipelines: Pipeline[] = [];

    //Add Pipeline variables
    private addPipelineDialog = false;

    /**
     * Vue: Run code after an instance is mounted.
     * (Loading the example data into the array before rendering the page.)
     */
    private async mounted(): Promise<void> {
        this.pipelines = ((await getMetaPipelines()) ?? []).map(pipeline => ({
            ...pipeline,
            minimized: false
        }));
    }

    /**
     * Deletes the specified pipeline.
     */
    private async deletePipeline(pipeline: MetaPipelineSummary): Promise<void> {
        await deleteMetaPipeline(pipeline.id);
        this.pipelines = this.pipelines.filter(item => item != pipeline);
    }

    /**
     * Adds a new pipeline to the data.
     * 
     * @param pipeline Id and description of the pipeline to create
     */
    private async addPipeline(pipeline: { id: string, description: string }): Promise<void> {
        await addMetaPipeline(pipeline.id, pipeline.description);
        this.addPipelineDialog = false;
        this.$router.push(`/pipelines/${fixedEncodeURIComponent(pipeline.id)}`);
    }
}
</script>
<style scoped>
.titlebar {
    display: flex;
    align-items:center;
}
</style>
