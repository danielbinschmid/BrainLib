<template>
    <div>
        <v-container fluid>
            <h1>Pipelines</h1>
            <br />
            <v-row class="d-flex align-center">
                <v-col
                    class="shrink"
                    v-for="(pipeline, index) in pipelines"
                    :key="pipeline.id"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    xs="12"
                >
                    <pipeline-card
                        :isVisible="index < numberOfPipelines"
                        :pipeline="pipeline"
                        @selectPipeline="activePipeline = pipeline"
                        @update:minimized="pipeline.minimized = $event"
                        @deletePipeline="deletePipeline"
                    />
                </v-col>

                <v-col
                    class="shrink justify-center"
                    align="center"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    xs="12"
                >
                    <v-tooltip bottom>
                        <template v-slot:activator="{ on, attrs }">
                            <v-btn
                                icon
                                color="accent"
                                v-bind="attrs"
                                v-on="on"
                                x-large
                            >
                                <v-icon x-large>mdi-plus-circle</v-icon>
                            </v-btn>
                        </template>
                        <span>Add New Pipeline</span>
                    </v-tooltip>
                </v-col>
            </v-row>

            <br />
            <br />
            <br />

            <v-row class="text-center d-flex align-center justify-space-around">
                <v-btn color="accent" @click="displayMorePipelines"
                    >Display More Pipelines</v-btn
                >
                <v-btn color="accent" @click="displayLessPipelines"
                    >Display Less Pipelines</v-btn
                >
            </v-row>

            <br />
            <br />
        </v-container>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
//import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import PipelineCard from "../components/PipelineCard.vue";
import exampleData, { IPipeline } from "../data/Pipeline";
import { PipelineStatus } from "../components/PipelineStatus";

/**
 * Main component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "PipelinesLayout",
    components: {
        PipelineCard,
    },
})
export default class PipelinesLayout extends Vue {
    private pipelineData: IPipeline[] = [];
    private activePipeline: IPipeline | null = null;
    private numberOfDisplayedPipelines = 8;
    private defaultNumberOfPipelines = 8;

    /**
     * Getter for the pipelines' data.
     */
    get pipelines(): IPipeline[] {
        return this.pipelineData;
    }

    /**
     * Getter of the number of pipelines, which should be displayed on the Web UI.
     */
    get numberOfPipelines(): number {
        return this.numberOfDisplayedPipelines;
    }

    /**
     * Increase the number of shown pipelines on the Web UI.
     */
    displayMorePipelines(): void {
        this.numberOfDisplayedPipelines += this.defaultNumberOfPipelines;

        if (this.numberOfPipelines > this.pipelines.length) {
            this.numberOfDisplayedPipelines = this.pipelines.length;
        }
    }
    /**
     * Decrease the number of shown pipelines on the Web UI.
     */
    displayLessPipelines(): void {
        if (this.numberOfPipelines % this.defaultNumberOfPipelines != 0) {
            this.numberOfDisplayedPipelines -=
                this.numberOfPipelines % this.defaultNumberOfPipelines;
        } else {
            this.numberOfDisplayedPipelines -= this.defaultNumberOfPipelines;
        }

        if (this.numberOfPipelines < this.defaultNumberOfPipelines) {
            this.numberOfDisplayedPipelines = this.defaultNumberOfPipelines;
        }
    }

    /**
     * Add more examples of pipelines to the Web UI.
     */
    addMoreExamplePipelines(): void {
        this.pipelineData.push({
            id: "Pipeline " + this.pipelineData.length,
            description: "This is an example description.",
            status: PipelineStatus.INITIALIZING,
            minimized: false,
            columnSize: 4,
        });
        this.numberOfDisplayedPipelines = this.pipelineData.length;
    }

    /**
     * Vue: Run code after an instance is created.
     * (Loading the example data into the array before rendering the page.)
     */
    created(): void {
        this.pipelineData = exampleData();
    }

    /**
     * Deletes the specified pipeline.
     */
    deletePipeline(pipeline: IPipeline): void {
        const arrayPosition = this.pipelines.indexOf(pipeline);
        this.pipelines.splice(arrayPosition, 1);
    }
}
</script>
