<template>
    <div>
        <pagination 
            title="Pipelines" 
            :items="currentPipelines"
            :stringify="stringifyPipeline"
            :orderings="pipelineOrderings"
            :pageSize.sync="pipelinesPageSize"
        >
            <template v-slot:append-title>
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
            </template>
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

    /**
     * Non-deleted pipelines
     */
    private get currentPipelines(): Pipeline[] {
        const pipelinesToDelete = this.$store.state.pipelinesToDelete as Record<string, any>;
        return this.pipelines.filter(pipeline => !pipelinesToDelete[pipeline.id]);
    }

    //Add Pipeline variables
    private addPipelineDialog = false;

    private readonly pipelineOrderings = [
        {
            name: "Last updated",
            order: (items: Pipeline[]) => items
        },
        {
            name: "Id",
            order: (items: Pipeline[]) => items.sort((a, b) => a.id.localeCompare(b.id))
        }
    ] 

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
        this.$store.commit("addPipelineToDelete", pipeline.id);
        const store = this.$store;

        this.$notifications.showNotification({
            icon: "mdi-delete",
            color: "warning",
            text: `Deleted pipeline ${pipeline.id}`,
            timeout: 10000,
            buttons: [{
                icon: "mdi-undo",
                text: "Undo",
                key: "undo"
            }],
            async onClose(action: string): Promise<void> {
                if (action == "undo") {
                    store.commit("removePipelineToDelete", pipeline.id);
                } else {
                    await deleteMetaPipeline(pipeline.id);
                }
            }
        })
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

    /**
     * Stringifies a pipeline
     */
    private stringifyPipeline(pipeline: Pipeline): string {
        return pipeline.id + ": " + pipeline.description;
    }

    /**
     * Getter for the page size
     */
    private get pipelinesPageSize(): number {
        return this.$store.state.persist.pipelinesPageSize;
    }

    /**
     * Setter for the page size
     */
    private set pipelinesPageSize(value: number) {
        this.$store.commit("setPipelinesPageSize", value);
    }
}
</script>
