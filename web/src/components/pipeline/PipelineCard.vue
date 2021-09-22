<template>
    <div>
        <v-expand-transition>
            <v-card
                :ripple="false"
                class="pa-md-4 mx-auto"
                @click.stop="pipeline.minimized = !pipeline.minimized"
            >
                <v-card-title>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span
                                class="card-title-flex-box"
                                v-bind="attrs"
                                v-on="on"
                                >{{ pipeline.id }}</span
                            >
                        </template>
                        <span v-if="!pipeline.minimized">{{ "Minimize" }}</span>
                        <span v-if="pipeline.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span v-bind="attrs" v-on="on">
                                <v-btn icon color="accent">
                                    <v-icon v-show="!pipeline.minimized"
                                        >mdi-window-minimize</v-icon
                                    >
                                    <v-icon v-show="pipeline.minimized"
                                        >mdi-window-maximize</v-icon
                                    >
                                </v-btn>
                            </span>
                        </template>
                        <span v-if="!pipeline.minimized">{{ "Minimize" }}</span>
                        <span v-if="pipeline.minimized">{{ "Maximize" }}</span>
                    </v-tooltip>

                    <v-dialog v-model="deleteDialog" persistent max-width="290">
                        <template v-slot:activator="{ on: dialog, attrs }">
                            <v-tooltip top>
                                <template v-slot:activator="{ on: tooltip }">
                                    <v-btn
                                        icon
                                        color="accent"
                                        v-bind="attrs"
                                        v-on="{ ...tooltip, ...dialog }"
                                    >
                                        <v-icon>
                                            mdi-close-thick
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span> {{ "Delete " + pipeline.id }} </span>
                            </v-tooltip>
                        </template>
                        <v-card>
                            <br />
                            <br />
                            <v-card-text class="text-center"
                                >Are you sure that you want to
                                <b>delete</b> this <b>pipeline</b>?</v-card-text
                            >
                            <v-card-actions>
                                <v-spacer></v-spacer>
                                <v-btn
                                    color="red"
                                    text
                                    @click="deleteDialog = false"
                                    @click.stop="
                                        $emit('deletePipeline', pipeline)
                                    "
                                    :isVisible="false"
                                >
                                    Delete
                                </v-btn>
                                <v-btn
                                    color="accent"
                                    text
                                    @click="deleteDialog = false"
                                >
                                    Cancel
                                </v-btn>
                            </v-card-actions>
                        </v-card>
                    </v-dialog>
                </v-card-title>

                <v-expand-transition>
                    <div
                        v-show="!pipeline.minimized"
                        @click="redirectToPipelineDesigner"
                    >
                        <v-divider></v-divider>

                        <v-card-text>
                            <b> Description: </b>

                            <br />

                            <div>
                                {{ pipeline.description }}
                            </div>

                            <br />

                            <b> Executions: </b>

                            <br />

                            <div class="text-center">
                                <span :style="{ color: '#0692FD' }">{{
                                    this.finishedExecutions
                                }}</span>
                                of
                                <span :style="{ color: '#0692FD' }">{{
                                    this.pipelineExecutionStatus.length
                                }}</span>
                                executions finished.
                            </div>

                            <br />

                            <b> Status </b>

                            <div class="d-flex align-center">
                                <v-icon 
                                    :color="isValid ? 'success' : 'error'" 
                                    large 
                                    class="mr-3"
                                >
                                    {{ isValid ? 'mdi-checkbox-marked-circle' : 'mdi-alert-circle'}}
                                </v-icon>
                                <label>
                                    {{ validationMessage }}
                                </label>
                            </div>
                            
                        </v-card-text>

                        <v-spacer></v-spacer>

                        <v-card-actions>
                            <v-row
                                class="ma-auto text-center d-flex align-end justify-end"
                            >
                                <v-tooltip top>
                                    <template
                                        v-slot:activator="{ on, attrs }"
                                    >
                                        <div class="text-center">
                                            <v-btn
                                                color="accent"
                                                @click.stop="
                                                    onRevalidateClick()
                                                "
                                                v-bind="attrs"
                                                v-on="on"
                                                class="mr-3"
                                            >
                                                Revalidate
                                            </v-btn>
                                        </div>
                                    </template>
                                    <span>
                                        {{
                                            "Revalidate " +
                                                pipeline.id
                                        }}
                                    </span>
                                </v-tooltip>
                                <v-tooltip top>
                                    <template
                                        v-slot:activator="{ on, attrs }"
                                    >
                                        <div class="text-center">
                                            <v-btn
                                                color="accent"
                                                @click.stop="
                                                    redirectToConfigurePage
                                                "
                                                v-bind="attrs"
                                                v-on="on"
                                            >
                                                Configure
                                            </v-btn>
                                        </div>
                                    </template>
                                    <span>{{
                                        "Configure " + pipeline.id
                                    }}</span>
                                </v-tooltip>
                            </v-row>
                        </v-card-actions>
                    </div>
                </v-expand-transition>
            </v-card>
        </v-expand-transition>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import * as api from "@/data/api";
import {
    getPipelineExecutions,
    fixedEncodeURIComponent,
    getValidationResult,
} from "@/api";
import { Pipeline } from "@/data/Pipeline";

/**
 * Pipeline card component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "PipelineCard",
    components: {},
})
export default class PipelineCard extends Vue {
    private deleteDialog = false;
    private pipelineExecutionStatus: api.PipelineExecutionStatus[] = [];
    private finishedExecutions = 0;

    /**
     * Manually set validation result
     */
    private currentValidationResult: api.PipelineValidationResult | null = null;

    /**
     * Gets the current validation result
     * If a manually set validation result is available, takes that,
     * otherwise defaults to the validationResult of the pipeline
     */
    private get validationResult(): api.PipelineValidationResult {
        return this.currentValidationResult ?? this.pipeline.validationResult;
    }

    /**
     * True if this pipeline is valid
     */
    private get isValid(): boolean {
        return this.validationResult.validationResult;
    }

    /**
     * Gets the message for the validation result
     */
    private get validationMessage(): string {
        if (this.isValid) {
            return "The Pipeline is valid"
        } else {
            return `Error: ${this.validationResult.pipelineValidationError?.message ?? "Unknown error"}`
        }
    }

    /**
     * Validates the MetaPipeline
     */
    private async onRevalidateClick(): Promise<void> {
        this.currentValidationResult = await getValidationResult(this.pipeline.id) ?? null;
    }

    /**
     * Defines the visibility of the card.
     */
    @Prop({ type: Boolean })
    isVisible!: boolean;

    /**
     * The pipeline, which should be rendered in the card.
     */
    @Prop({ type: Object })
    pipeline!: Pipeline;

    /**
     * Vue: Run code after an instance is mounted.
     * (Loading the example data into the array before rendering the page.)
     */
    private async mounted(): Promise<void> {
        this.pipelineExecutionStatus =
            (await getPipelineExecutions(this.pipeline.id)) ?? [];
    }

    /**
     * Filters the pipeline execution status into just those whose status is either "Failed" or "Success" indicating that the pipeline execution has finished.
     */
    private get filteredExecutions(): api.PipelineExecutionStatus[] {
        return this.pipelineExecutionStatus.filter(
            (input) =>
                input.executionStatus == "Failed" ||
                input.executionStatus == "Success"
        );
    }

    /**
     * Computes the number of finished pipeline executions.
     */
    private get computeFinishedExecutions(): number {
        this.finishedExecutions = this.filteredExecutions.length;
        return this.finishedExecutions;
    }

    /**
     * Redirects the user to the pipeline designer of the current meta pipeline.
     */
    private redirectToPipelineDesigner(): void {
        this.$router.push(
            `/pipelines/${fixedEncodeURIComponent(this.pipeline.id)}`
        );
    }

    /**
     * Redirects the user to the configure page of the current meta pipeline.
     */
    private redirectToConfigurePage(): void {
        // ID missing?
        this.$router.push(`/pipelines/${fixedEncodeURIComponent(this.pipeline.id)}/configure`);
    }
}
</script>

<style>
.card-title-flex-box {
    flex: 1 0 0px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>
